import unittest, struct, os
from pathlib import Path
from okformat.reader import read_ok, FormatError

def sample():
    return (b'OpenKlest-1.1~'+struct.pack('<BIII',1,1,3,30)+struct.pack('<3HI4H',120,120,120,1,0,0,104,3)+'КОТ'.encode('utf-16-le')+struct.pack('<H',5)+'Зверь'.encode('utf-16-le')+b'~OpenKlest')

class ReaderTests(unittest.TestCase):
    def test_sample(self):
        p=read_ok(sample()); self.assertEqual(p.words[0].answer,'КОТ'); self.assertEqual(p.words[0].question,'Зверь')
    def test_truncation(self):
        b=sample()
        for i in range(len(b)):
            with self.subTest(i=i), self.assertRaises(FormatError): read_ok(b[:i])
    def test_trailing(self):
        with self.assertRaises(FormatError): read_ok(sample()+b'x')
    def test_dimensions(self):
        b=bytearray(sample()); struct.pack_into('<I',b,15,0xffffffff)
        with self.assertRaises(FormatError): read_ok(b)
    def test_originals(self):
        root=os.getenv('OK_CORPUS')
        if not root: self.skipTest('Укажите OK_CORPUS')
        files=list(Path(root).rglob('*.ok')); self.assertTrue(files)
        for p in files:
            with self.subTest(file=p): read_ok(p.read_bytes())
