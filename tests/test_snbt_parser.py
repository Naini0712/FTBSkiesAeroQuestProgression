import unittest
from pathlib import Path
from scripts.snbt_parser import loads, load

class ParserTests(unittest.TestCase):
    def test_relaxed(self):
        self.assertEqual(loads('{a: 1L b: [{x: true} {x: 2.5d}] c: {}}'), {'a':1,'b':[{'x':True},{'x':2.5}],'c':{}})
    def test_strings(self):
        self.assertEqual(loads(r'{"0012": "日本語 \"quoted\"" "mod:key": "a\\b"}'), {'0012':'日本語 "quoted"','mod:key':'a\\b'})
    def test_arrays(self):
        self.assertEqual(loads('[I; 1, -2, 3]'), [1,-2,3])
    def test_invalid(self):
        for source in ('{a:}', '{a:1', '{} extra', '{a:1 a:2}'):
            with self.subTest(source=source), self.assertRaises(ValueError):
                loads(source)
    def test_real_data(self):
        files = sorted(Path('data').rglob('*.snbt'))
        self.assertTrue(files)
        for path in files:
            with self.subTest(path=path):
                self.assertIsInstance(load(path), dict)

if __name__ == '__main__':
    unittest.main()
