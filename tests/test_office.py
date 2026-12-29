import pathlib, tempfile, unittest
from core import db, office, queue, render


class Office(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.w = pathlib.Path(self.tmp.name); self.path = self.w/'t.db'

    def tearDown(self): self.tmp.cleanup()

    def status(self, *lines): (self.w/'run_2D_3D_ep10.log').write_text('\n'.join(lines), 'utf-8')

    def test_no_database(self):
        self.assertIsNone(office.snapshot(self.w, self.path)); self.assertFalse(self.path.exists())

    def test_render_and_incident(self):
        con = db.connect(self.path); render.add(con, '2D_3D', 'ep10'); queue.claim(con, 'render:1', ['render'])
        db.open_incident(con, 3, 'publish', 'x', 'bài hỏng'); con.close()
        self.status('== BAT DAU 2026-01-01T11:00:00 ==', 'TIEN_DO 18 dựng nền')
        s = office.snapshot(self.w, self.path)
        self.assertEqual((s['render']['percent'], s['render']['started'], s['render']['label']), (18, '11:00', 'Tập 10 · dựng nền · 18%'))
        self.assertEqual([i['cause'] for i in s['incidents']], ['bài hỏng'])

    def test_only_the_last_run_counts(self):
        self.status('== BAT DAU 2026-01-01T09:00:00 ==', 'TIEN_DO 90 ghép', '== BAT DAU 2026-01-01T11:00:00 ==')
        self.assertEqual(office.label(office.progress(self.w, '2D_3D', 'ep10')), 'Tập 10 · đang render')
        self.assertIsNone(office.progress(self.w, '2D_3D', 'ep11'))

if __name__ == '__main__':
    unittest.main()
