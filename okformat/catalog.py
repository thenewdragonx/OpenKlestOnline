"""Автономная подготовка статического каталога для Apache."""
import argparse
import hashlib
import json
from pathlib import Path
from .reader import read_ok, FormatError


def model(p):
    starts = {pos: i+1 for i,pos in enumerate(sorted({(w.row,w.column) for w in p.words}))}
    letters = {}
    words = []
    for w in p.words:
        cells = []
        for i, letter in enumerate(w.answer):
            y = w.row + i*(w.direction == 'v')
            x = w.column + i*(w.direction == 'h')
            if y >= p.rows or x >= p.columns or not p.grid[y][x]:
                raise FormatError('Некорректная клетка')
            if (y,x) in letters and letters[y,x] != letter:
                raise FormatError('Несогласованное пересечение')
            letters[y,x] = letter
            cells.append([y,x])
        words.append(dict(number=starts[w.row,w.column], direction=w.direction,
                          question=w.question, answer=w.answer, cells=cells))
    if not words:
        raise FormatError('Нет слов')
    return dict(schema=1, language_flag=p.language_flag, rows=p.rows, columns=p.columns,
                grid=[''.join('.' if c else '#' for c in row) for row in p.grid], words=words)


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',',':'), sort_keys=True).encode('utf-8')


def build(source, destination):
    """Создаёт новый каталог; существующий не перезаписывает."""
    source, destination = Path(source), Path(destination)
    if not source.is_dir():
        raise ValueError('Нет исходного каталога')
    files = sorted(p for p in source.rglob('*') if p.is_file() and p.suffix.lower()=='.ok')
    if not files:
        raise ValueError('Нет файлов .ok')
    destination.mkdir(parents=True, exist_ok=False)
    (destination/'puzzles').mkdir()
    entries, errors = {}, []
    for path in files:
        try:
            with path.open('rb') as f:
                data = f.read(5*1024*1024+1)
            obj = model(read_ok(data))
        except (FormatError, OSError) as exc:
            errors.append(dict(file=str(path.relative_to(source)), error=str(exc)))
            continue
        payload = encode(obj)
        key = hashlib.sha256(payload).hexdigest()
        if key not in entries:
            (destination/'puzzles'/f'{key}.json').write_bytes(payload)
            entries[key] = dict(id=key, path=f'puzzles/{key}.json', rows=obj['rows'], columns=obj['columns'], language_flag=obj['language_flag'])
    report = dict(total=len(files), unique=len(entries), rejected=len(errors), duplicates=len(files)-len(entries)-len(errors), errors=errors)
    (destination/'index.json').write_bytes(encode(dict(schema=1,puzzles=list(entries.values()))))
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args=parser.parse_args()
    report=build(args.source,args.destination)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return int(bool(report['rejected']))

if __name__=='__main__':
    raise SystemExit(main())
