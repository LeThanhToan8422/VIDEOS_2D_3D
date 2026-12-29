import json, os, pathlib, tempfile, unittest
from core import db, orchestrator, preview, queue, render, state, worker

PIPE = {'built': 'episodes/{ep}/scene.py', 'build': 'b.py', 'preview': 'v.py', 'preview_inputs': ['engine/*.py', 'series/s/episodes/{ep}/*.py'], 'review': 'r.py', 'package': 'p.py'}


class Preview(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name)
        self.sd = self.root/'series'/'s'; (self.sd/'episodes'/'ep01').mkdir(parents=True); (self.sd/'scripts').mkdir(); (self.sd/'publish').mkdir(); (self.root/'engine').mkdir()
        (self.sd/'series.json').write_text(json.dumps({'render': 'render.py', 'pipeline': PIPE}), 'utf-8')
        (self.root/'series'/'kenh.json').write_text('{"default_series": "x"}', 'utf-8')
        (self.sd/'scripts'/'ep01.ep').write_text('x'); (self.sd/'episodes'/'ep01'/'scene.py').write_text('1'); (self.root/'engine'/'draw.py').write_text('v1')
        self.path = self.root/'t.db'; self.con = db.connect(self.path)

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def tick(self): return [s for _, s in orchestrator.tick(self.con, self.root)]

    def judge(self, ok):
        def handler(payload, task):
            c = db.connect(self.path); preview.record(c, 's:ep01', preview.stamp(self.root, PIPE['preview_inputs'], 'ep01'), ok, 9 if ok else 6, [], 'm'); c.close()
        worker.run_one(self.path, 'w', ['ai'], {'preview': handler})

    def test_render_waits_for_passing_frames_and_redoes_them_after_a_fix(self):
        self.assertEqual(self.tick(), ['preview']); self.judge(False)
        self.assertEqual((self.tick(), self.tick()), ([], []))
        self.assertIsNone(render.find(self.con, 's', 'ep01'))
        self.assertEqual(self.con.execute("SELECT count(*) FROM incidents WHERE resolved_at IS NULL").fetchone()[0], 1)
        (self.root/'engine'/'draw.py').write_text('v2 đã sửa')                  # sửa mã -> khung mẫu cũ hết hiệu lực
        self.assertEqual(self.tick(), ['preview']); self.judge(True)
        self.assertEqual(self.tick(), ['render'])
        self.assertEqual(self.con.execute("SELECT count(*) FROM incidents WHERE resolved_at IS NULL").fetchone()[0], 0)

    def test_job_already_queued_is_held_without_using_an_attempt(self):
        render.add(self.con, 's', 'ep01')
        runner = render.Runner(self.root, self.root, lambda s, e: False, lambda s, e: preview.passed(self.con, self.root, s, e))
        worker.run_one(self.path, 'r', ['render'], {'render': runner})
        row = render.find(self.con, 's', 'ep01')
        self.assertEqual((row['status'], row['attempts'], row['error']), ('QUEUED', 0, 'chờ duyệt khung mẫu'))
        self.assertEqual(self.tick(), ['preview'])                              # điều phối vẫn xếp khung mẫu cho việc đang chờ

    def test_preview_score_can_never_approve_an_episode(self):
        self.tick()
        self.con.execute("UPDATE episodes SET status='QUALITY_REVIEW'")
        preview.record(self.con, 's:ep01', 'x', True, 10, [], 'm')
        with self.assertRaises(state.Rejected): state.episode(self.con, 's:ep01', 'APPROVED', 'ceo', 'x')

    def test_series_without_preview_is_not_blocked(self):
        (self.sd/'series.json').write_text('{}', 'utf-8')
        self.assertTrue(preview.passed(self.con, self.root, 's', 'ep01'))


if __name__ == '__main__': unittest.main()
