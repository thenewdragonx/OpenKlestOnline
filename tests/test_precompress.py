import gzip, tempfile, unittest
from pathlib import Path
from okformat.precompress import prepare
class CompressionTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.json'; p.write_bytes(b'{"a":1}'*100)
            count, raw, packed=prepare(d)
            self.assertEqual(count,1); self.assertLess(packed,raw)
            q=p.with_suffix('.json.gz'); first=q.read_bytes()
            self.assertEqual(gzip.decompress(first),p.read_bytes())
            prepare(d); self.assertEqual(first,q.read_bytes())
    def test_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'private.txt').write_text('x')
            self.assertEqual(prepare(d),(0,0,0))
