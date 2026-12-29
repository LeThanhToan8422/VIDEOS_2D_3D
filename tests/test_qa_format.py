import json, pathlib, tempfile, unittest
from core import qa


class SeriesFormat(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name); (self.root/'series'/'s').mkdir(parents=True)
        self.base = {'fps': '24/1', 'long': {'size': [1920, 1080], 'seconds': [60, 1200]}, 'short': {'size': [1080, 1920], 'seconds': [10, 180]}, 'min_mean_db': -35}

    def tearDown(self): self.tmp.cleanup()

    def limits(self, fmt):
        (self.root/'series'/'s'/'series.json').write_text(json.dumps({'format': fmt} if fmt is not None else {}), 'utf-8')
        return qa.for_series(self.base, self.root, 's')

    def test_series_declares_vertical_video(self):
        got = self.limits({'size': [1080, 1920], 'fps': '30/1', 'seconds': [10, 180]})
        self.assertEqual((got['fps'], got['long']), ('30/1', {'size': [1080, 1920], 'seconds': [10, 180]}))
        self.assertEqual(self.base['long']['size'], [1920, 1080])                 # mức chung không bị sửa

    def test_bad_declaration_keeps_the_common_gate(self):
        for fmt in (None, 'x', {'size': [10, 10], 'fps': '1/1', 'seconds': [0, 99999]}, {'min_mean_db': -99}):
            self.assertEqual(self.limits(fmt), self.base, fmt)


if __name__ == '__main__': unittest.main()
