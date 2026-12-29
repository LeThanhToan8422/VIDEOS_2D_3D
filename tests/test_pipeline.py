import pathlib, tempfile, unittest
from core import db, pipeline, qa, worker

LOG = lambda *a, **k: None


class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name)
        out = self.root/'series'/'s'/'output'; out.mkdir(parents=True); (self.root/'series'/'s'/'series.json').write_text('{}', 'utf-8')
        self.f = out/'ep01_FULL.mp4'; self.f.write_bytes(b'ban 1'); self.path = self.root/'t.db'; self.con = db.connect(self.path); self.measured = 0; self.broken = False

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def check(self, con, eid, root, log=LOG):
        def measure(f):
            self.measured += 1
            return {'broken': 'hỏng'} if self.broken else {'duration': 100, 'video': {'codec': 'h264', 'width': 1920, 'height': 1080, 'fps': '24/1'},
                    'audio': {'codec': 'aac'}, 'errors': [], 'black': [], 'silence': [], 'freeze': [], 'mean_volume': -18, 'max_volume': -2}
        return qa.episode(con, eid, root, measure, log=LOG)

    def gate(self): return pipeline.gate(self.con, 's', 'ep01', self.root, self.check, log=LOG)

    def open_incidents(self): return self.con.execute("SELECT count(*) FROM incidents WHERE subsystem='qa' AND resolved_at IS NULL").fetchone()[0]

    def test_checks_again_only_when_the_video_changed(self):
        self.assertEqual((self.gate(), self.gate(), self.measured), ([], [], 1))
        self.f.write_bytes(b'ban 2'); self.broken = True
        self.assertIn('hỏng', self.gate()[0]); self.assertEqual((self.measured, self.open_incidents()), (2, 1))
        self.f.write_bytes(b'ban 3'); self.broken = False
        self.assertEqual((self.gate(), self.open_incidents()), ([], 0))

    def test_missing_video_is_blocked(self):
        self.f.unlink(); self.assertTrue(self.gate())

    def test_queued_check_runs_and_a_bad_video_is_a_result_not_a_job_failure(self):
        self.broken = True; tid, _ = pipeline.queue_qa(self.con, 's', 'ep01', 1)
        self.assertEqual(pipeline.waiting(self.con), 1)
        worker.run_one(self.path, 'w', [pipeline.LANE], {'qa': pipeline.handle_qa(self.path, self.root, self.check)})
        self.assertEqual(self.con.execute('SELECT status FROM tasks WHERE task_id=?', (tid,)).fetchone()[0], 'SUCCEEDED')
        self.assertEqual(self.open_incidents(), 1)


if __name__ == '__main__': unittest.main()
