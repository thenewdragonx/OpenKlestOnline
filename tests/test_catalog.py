import unittest
import tempfile
import json
from pathlib import Path
from dataclasses import replace
from tests.test_reader import sample
from okformat.reader import read_ok, FormatError, Word
from okformat.catalog import model, build

class CatalogTests(unittest.TestCase):
    def test_numbering(self):
        p=read_ok(sample())
        m=model(p)
        self.assertEqual(m['words'][0]['number'],1)
        self.assertEqual(m['words'][0]['cells'],[[0,0],[0,1],[0,2]])
    def test_conflict(self):
        p=read_ok(sample())
        with self.assertRaises(FormatError):
            model(replace(p,words=p.words+(Word(0,0,'v','А','?'),)))
    def test_shared_number(self):
        p=read_ok(sample())
        m=model(replace(p,words=p.words+(Word(0,0,'v','К','?'),)))
        self.assertEqual([w['number'] for w in m['words']],[1,1])
    def test_catalog(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); src=root/'src'; src.mkdir()
            for name in ('a.ok','b.OK'): (src/name).write_bytes(sample())
            (src/'bad.ok').write_bytes(b'bad')
            out=root/'out'; r=build(src,out)
            self.assertEqual((r['unique'],r['duplicates'],r['rejected']),(1,1,1))
            index=json.loads((out/'index.json').read_bytes())
            self.assertEqual(json.loads((out/index['puzzles'][0]['path']).read_bytes()),model(read_ok(sample())))
            with self.assertRaises(FileExistsError): build(src,out)
