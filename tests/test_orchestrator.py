import json, pathlib, tempfile, unittest
from unittest import mock
from core import config, db, importer, orchestrator, pipeline, queue, render, worker

PIPE = {'script': 'S_MUA_2/TAP_{n:02d}*.md', 'built': 'episodes/{ep}/done.txt', 'build': 'b.py', 'review': 'r.py', 'package': 'p.py'}


class Flow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name)
        self.sd = self.root/'series'/'s'; (self.sd/'S_MUA_2').mkdir(parents=True); (self.sd/'publish').mkdir()
        (self.sd/'series.json').write_text(json.dumps({'name': 'S', 'pipeline': PIPE}), 'utf-8')
        for n in (1, 2): (self.sd/'S_MUA_2'/f'TAP_{n:02d}.md').write_text('x', 'utf-8')
        self.path = self.root/'t.db'; self.con = db.connect(self.path)

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def tick(self): return orchestrator.tick(self.con, self.root)
    def status(self, n=1): return self.con.execute('SELECT status FROM episodes WHERE number=?', (n,)).fetchone()[0]
    def take(self, lane, do):
        worker.run_one(self.path, 'w', [lane], {t: (lambda p, task: do(p)) for t in ('build', 'qa', 'review', 'package')})

    def check(self, passed):
        def fake(p):
            uri = 'series/s/output/ep01_FULL.mp4'; con = db.connect(self.path)
            files = {uri: {'sha256': importer.sha256(self.root/uri), 'fail': [] if passed else ['đen hình'], 'warn': []}}
            con.execute('INSERT INTO qa_reports VALUES(?,?,?,?,?,?,?,?)', (db.new_id(), 's:ep01', passed, None, db.dumps({'files': files}), 'qa.technical', 'v', db.now())); con.close()
        return fake

    def review(self, score):
        def fake(p):
            con = db.connect(self.path); sha = importer.sha256(self.sd/'output'/'ep01_FULL.mp4')
            con.execute('INSERT INTO qa_reports VALUES(?,?,?,?,?,?,?,?)', (db.new_id(), 's:ep01', 1, score, db.dumps({'sha256': sha}), 'qa.content', 'v', db.now())); con.close()
        return fake

    def test_only_one_episode(self):
        self.assertEqual(orchestrator.tick(self.con, self.root, only='s:ep02'), [('s:ep02', 'build')])
        self.assertEqual(self.status(1), 'SCRIPT_APPROVED')                          # tập khác không bị đụng
        self.assertTrue(orchestrator.live(self.con, 's:ep02'))
        self.take('ai', lambda p: None)
        self.assertFalse(orchestrator.live(self.con, 's:ep02'))

    def test_series_stopped_after_last_episode(self):
        """end_at: tập sau tập cuối không được dựng, series đó không nghiên cứu hay viết thêm"""
        (self.sd/'series.json').write_text(json.dumps({'name': 'S', 'pipeline': dict(PIPE, end_at=1, research='x.py', write='w.py')}), 'utf-8')
        self.assertEqual(self.tick(), [('s:ep01', 'build')])
        self.take('ai', lambda p: None)
        self.assertNotIn('s:ep02', [e for e, _ in self.tick()])
        import datetime as dt
        self.assertEqual(orchestrator.daily(self.con, self.root, dt.datetime(2026, 12, 30, 23, 0)), [])

    def produce(self):
        """dựng và render xong tập 1"""
        self.assertEqual(self.tick(), [('s:ep01', 'build')])                        # mỗi lúc chỉ dựng một tập
        self.assertEqual(self.tick(), [])
        def built(p): (self.sd/'episodes'/'ep01').mkdir(parents=True); (self.sd/'episodes'/'ep01'/'done.txt').write_text('')
        self.take('ai', built)
        self.assertIn(('s:ep01', 'render'), self.tick())
        task = queue.claim(self.con, 'r', ['render'])
        (self.sd/'output').mkdir(); (self.sd/'output'/'ep01_FULL.mp4').write_bytes(b'video'); queue.complete(self.con, task['task_id'], 'r')

    def test_one_episode_from_script_to_package(self):
        self.produce()
        self.assertIn(('s:ep01', 'qa'), self.tick()); self.take('cpu', self.check(1))
        self.assertIn(('s:ep01', 'review'), self.tick()); self.assertEqual(self.status(), 'QUALITY_REVIEW')
        worker.run_one(self.path, 'w', ['ai'], {'build': lambda *a: None, 'review': lambda p, t: self.review(8.5)(p)})
        worker.run_one(self.path, 'w', ['ai'], {'build': lambda *a: None, 'review': lambda p, t: self.review(8.5)(p)})
        self.assertNotIn('package', [s for _, s in self.tick()]); self.assertEqual(self.status(), 'APPROVED')     # tự đóng gói mặc định tắt
        config.set(self.con, 'pipeline.auto_package', True, 'ceo', 'thử')
        self.assertIn(('s:ep01', 'package'), self.tick())
        (self.sd/'publish'/'manifest.json').write_text('{"output/ep01_FULL.mp4": 5}', 'utf-8')
        self.assertNotIn('s:ep01', [e for e, _ in self.tick()])

    def test_bad_video_stops_and_raises_incident_without_rerender(self):
        self.produce(); self.tick(); self.take('cpu', self.check(0))
        self.assertNotIn('s:ep01', [e for e, _ in self.tick()]); self.assertNotIn('s:ep01', [e for e, _ in self.tick()])
        self.assertEqual(self.status(), 'REVISION_REQUIRED')
        self.assertEqual(self.con.execute("SELECT count(*) FROM incidents WHERE subsystem='episode' AND resolved_at IS NULL").fetchone()[0], 1)

    def test_low_score_is_not_approved(self):
        self.produce(); self.tick(); self.take('cpu', self.check(1)); self.tick(); self.review(6.9)({})
        self.tick(); self.assertEqual(self.status(), 'REVISION_REQUIRED')

    def scored(self, score):
        self.produce(); self.tick(); self.take('cpu', self.check(1)); self.tick(); self.review(score)({}); self.tick()

    def test_boss_approves_from_seven_and_records_it(self):
        self.scored(7.0); self.assertEqual(self.status(), 'APPROVED')
        self.assertEqual(self.con.execute("SELECT count(*) FROM decision_keys WHERE key='approve:s:ep01'").fetchone()[0], 1)

    def test_boss_rule_can_be_turned_off_by_owner(self):
        config.set(self.con, 'quality.boss_floor', False, 'owner', 'thử')
        self.scored(7.5); self.assertEqual(self.status(), 'REVISION_REQUIRED')

    def test_published_and_held_are_left_alone(self):
        (self.sd/'publish'/'state.json').write_text('{"days": {"ep01": "2026-01-01"}}', 'utf-8')
        (self.sd/'publish'/'hold.json').write_text('{"ep02": "x"}', 'utf-8')
        self.assertEqual(self.tick(), [])

    def test_quota_waits_without_using_an_attempt(self):
        self.tick()
        def later(p): raise queue.Later(3600, 'hết hạn mức')
        self.take('ai', later)
        r = self.con.execute("SELECT status, attempts FROM tasks WHERE type='build'").fetchone()
        self.assertEqual(tuple(r), ('QUEUED', 0)); self.assertIsNone(queue.claim(self.con, 'w', ['ai']))

    def test_job_that_reports_success_without_result_is_flagged_not_looped(self):
        self.tick(); self.take('ai', lambda p: None)
        self.assertEqual(self.tick(), [('s:ep02', 'build')])
        self.assertEqual(self.con.execute("SELECT count(*) FROM incidents WHERE subsystem='orchestrator' AND resolved_at IS NULL").fetchone()[0], 1)

    def test_exit_code_contract(self):
        run = lambda code: type('R', (), {'returncode': code, 'stdout': '', 'stderr': 'e'})()
        h = lambda code: orchestrator.command(self.root, 'build', run=lambda *a, **k: run(code))({'series': 's', 'ep': 'ep01'}, {})
        h(0)
        with self.assertRaises(queue.Later): h(75)
        with self.assertRaises(RuntimeError): h(1)


if __name__ == '__main__': unittest.main()
