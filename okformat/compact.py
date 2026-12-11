"""Компактный индекс существующего каталога; проверяет SHA-256 каждого файла."""
import json, hashlib, re, sys
from pathlib import Path

def compact(root):
    root=Path(root)
    source=json.loads((root/'index.json').read_bytes())
    if source['schema']!=1: raise ValueError('schema')
    languages={}; seen=set()
    for entry in source['puzzles']:
        key=entry['id']
        if not re.fullmatch('[a-f0-9]{64}',key) or key in seen: raise ValueError('id')
        data=(root/'puzzles'/f'{key}.json').read_bytes()
        if hashlib.sha256(data).hexdigest()!=key: raise ValueError('hash')
        p=json.loads(data)
        if p['language_flag']!=entry['language_flag']: raise ValueError('language')
        seen.add(key); languages.setdefault(str(p['language_flag']),[]).append(key)
    if not seen: raise ValueError('empty')
    out=root/'compact-index.json'; tmp=root/'compact-index.tmp'
    tmp.write_text(json.dumps({'schema':1,'languages':languages},separators=(',',':')),encoding='utf-8'); tmp.replace(out)
    return len(seen)

if __name__=='__main__': print(compact(sys.argv[1]))
