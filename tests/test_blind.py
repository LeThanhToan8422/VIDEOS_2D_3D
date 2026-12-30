"""Chấm mù: đạt khi bằng hoặc hơn kênh mẫu; series chấm mù thiếu kết quả thì không duyệt được."""
import json, pathlib, tempfile, unittest
from core import state
from engine import blind


class Blind(unittest.TestCase):
    key = [['mau', str(i)] for i in range(12)]+[['minh', str(i)] for i in range(12)]

    def test_equal_passes(self): self.assertTrue(blind.verdict(self.key, [[5]*24, [5]*24])['dat'])
    def test_lower_fails(self): self.assertFalse(blind.verdict(self.key, [[6]*12+[5]*12]*2)['dat'])
    def test_one_rater_rejected(self):
        with self.assertRaises(ValueError): blind.verdict(self.key, [[5]*24])
    def test_short_sheet_rejected(self):
        with self.assertRaises(ValueError): blind.verdict(self.key, [[5]*23, [5]*24])
    def test_few_frames_rejected(self):
        with self.assertRaises(ValueError): blind.verdict(self.key[6:18], [[5]*12, [5]*12])

    def test_sheet_keeps_frame_shape(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            top = pathlib.Path(d)
            def folder(name, size):
                (top/name).mkdir()
                for i in range(12): Image.new('RGB', size).save(top/name/f'{i:02d}.jpg')
                return top/name
            refs = [folder(f'm{i}', (1280, 720)) for i in range(3)]
            sheet, _ = blind.sheet(top/'ra', refs, folder('minh', (1920, 1080)), seed=1)
            self.assertEqual(Image.open(sheet).width, 4*(426+8))
            with self.assertRaises(SystemExit): blind.sheet(top/'ra2', refs, folder('doc', (1080, 1920)), seed=1)

    def test_method_declared(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d)/'series'/'x'/'series.json'; f.parent.mkdir(parents=True)
            f.write_text(json.dumps({'review': {'method': 'blind'}}), 'utf-8')
            self.assertTrue(state.blind(pathlib.Path(d), 'x')); self.assertFalse(state.blind(pathlib.Path(d), 'y'))


if __name__ == '__main__': unittest.main()
