"""Предварительное gzip-сжатие публичных ресурсов, без сторонних библиотек."""
import gzip
import sys
from pathlib import Path

def prepare(root):
    count = raw = packed = 0
    for p in sorted(Path(root).rglob('*')):
        if not p.is_file() or p.is_symlink() or p.suffix not in {'.json', '.css', '.mjs', '.js'}:
            continue
        data = p.read_bytes()
        compressed = gzip.compress(data, compresslevel=9, mtime=0)
        target = p.with_name(p.name + '.gz')
        tmp = target.with_suffix('.gz.tmp')
        tmp.write_bytes(compressed)
        tmp.replace(target)
        count += 1; raw += len(data); packed += len(compressed)
    return count, raw, packed

if __name__ == '__main__':
    for root in sys.argv[1:]: print(root, prepare(root))
