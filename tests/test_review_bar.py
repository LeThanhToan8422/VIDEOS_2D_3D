"""Mức đạt riêng của series chỉ siết thêm, không bao giờ nới."""
import json, pathlib, tempfile, unittest
from core import state


class Bar(unittest.TestCase):
    def check(self, cfg):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d)/'series'/'x'/'series.json'; f.parent.mkdir(parents=True); f.write_text(json.dumps(cfg), 'utf-8')
            return state.bar(pathlib.Path(d), 'x')

    def test_declared(self): self.assertEqual(self.check({'review': {'pass': 9}}), 9)
    def test_absent(self): self.assertEqual(self.check({}), 0)
    def test_bad_value_blocks(self): self.assertEqual(self.check({'review': {'pass': 'thap'}}), 10)


if __name__ == '__main__': unittest.main()
