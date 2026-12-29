import pathlib, tempfile, unittest
from core import db, office, queue, render


class Office(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.w = pathlib.Path(self.tmp.name); self.path = self.w/'t.db'

    def tearDown(self): self.tmp.cleanup()

    def status(self, *lines): (self.w/'run_ep10.status.txt').write_text('\n'.join(lines), 'utf-8')

    def test_no_database(self):
        self.assertIsNone(office.snapshot(self.w, self.path)); self.assertFalse(self.path.exists())

    def test_render_and_incident(self):
        con = db.connect(self.path); render.add(con, 'tay_du_ky', 'ep10'); queue.claim(con, 'render:1', ['render'])
        db.open_incident(con, 3, 'publish', 'x', 'bài hỏng'); con.close()
        self.status('11:00:00 BAT DAU ep10: scene01', '11:00:01 scene01: XONG 30.0s -> a.mp4', '11:10:00 scene02: render lan 1, da co 0/100')
        fr = self.w/'tay_du_ky'/'ep10'/'scene02'/'frames'; fr.mkdir(parents=True)
        for i in range(50): (fr/f'{i:05d}.png').touch()
        s = office.snapshot(self.w, self.path)
        self.assertEqual((s['render']['scene'], s['render']['frames'], s['render']['percent']), (2, 50, 18))
        self.assertEqual([i['cause'] for i in s['incidents']], ['bài hỏng'])

    def test_between_scenes_and_finishing(self):
        self.status('11:00:00 BAT DAU', '11:00:01 scene01: render lan 1, da co 0/10', '11:00:02 scene01: XONG 1.0s -> a.mp4')
        self.assertEqual(office.label(office.progress(self.w, 'tay_du_ky', 'ep10')), 'Tập 10 · đã xong 1/8 cảnh')
        self.status(*[f'11:00:00 scene0{i}: da xong, bo qua' for i in range(1, 9)])
        self.assertTrue(office.progress(self.w, 'tay_du_ky', 'ep10')['finishing'])


if __name__ == '__main__':
    unittest.main()
