"""mã dùng chung không được biết tên series nào: thêm hay xoá một series không được làm hỏng hệ thống"""
import pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
NAMES = ('tai_sao', 'tay_du_ky', 'what_if')


class SeriesIndependent(unittest.TestCase):
    def shared(self):
        for folder in ('core', 'studio', 'engine', '.github'):
            yield from (f for f in (ROOT/folder).rglob('*') if f.suffix in ('.py', '.yml', '.html'))

    def test_no_series_name_in_shared_code(self):
        names = set(NAMES) | {f.parent.name for f in (ROOT/'series').glob('*/series.json')}
        bad = [f'{f.relative_to(ROOT)}: {n}' for f in self.shared() for n in names if n in f.read_text('utf-8')]
        self.assertEqual(bad, [])

    def test_office_page_loads_nothing_from_a_series(self):
        self.assertNotIn('/file/publish/', (ROOT/'studio'/'office3d.html').read_text('utf-8'))
        for name in ('three.min.js', 'kit.js'): self.assertTrue((ROOT/'studio'/'office'/name).exists(), name)


if __name__ == '__main__': unittest.main()
