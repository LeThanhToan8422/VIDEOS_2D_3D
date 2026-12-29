"""việc hằng ngày, tự sửa mã, chính sách/bản quyền, chấm Agent"""
import json, pathlib, tempfile, unittest, datetime as dt
from core import actions, agent_bench, agents, ceo, config, db, orchestrator, policy, queue, repair

PIPE = {'research': 'r.py', 'write': 'w.py'}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name)
        (self.root/'series'/'s').mkdir(parents=True); (self.root/'series'/'s'/'series.json').write_text(json.dumps({'pipeline': PIPE}), 'utf-8')
        self.con = db.connect(self.root/'c.db'); agents.seed(self.con)

    def tearDown(self): self.con.close(); self.tmp.cleanup()


class Daily(Base):
    def test_once_a_day_after_meeting_time(self):
        self.assertEqual(orchestrator.daily(self.con, self.root, dt.datetime(2026, 1, 1, 8, 0)), [])
        self.assertEqual(orchestrator.daily(self.con, self.root, dt.datetime(2026, 1, 1, 9, 30)), [('s', 'research'), ('s', 'write')])
        self.assertEqual(orchestrator.daily(self.con, self.root, dt.datetime(2026, 1, 1, 15, 0)), [])
        self.assertEqual(len(orchestrator.daily(self.con, self.root, dt.datetime(2026, 1, 2, 9, 30))), 2)


class Repair(Base):
    def test_one_attempt_per_dead_job_and_only_when_enabled(self):
        tid, _ = queue.enqueue(self.con, 'package', {}, 'k', lane='publish', side_effect=True)
        queue.claim(self.con, 'w', ['publish']); queue.fail(self.con, tid, 'w', 'hỏng', permanent=True); ceo.step(self.con)
        seen = []
        def attempt(con, key, problem, repo):
            seen.append(key)
            repair.decisions.record(con, f'repair:{key}:fix/x', 'ceo', {}, [], 'giữ nhánh chờ', 'x', 'y'); return 'STAGED', '', 'fix/x'
        self.assertIsNone(repair.auto(self.con, self.root, attempt))              # đang tắt
        config.set(self.con, 'repair.enabled', True, 'owner', 'thử')
        self.assertEqual(repair.auto(self.con, self.root, attempt), 'STAGED'); self.assertIsNone(repair.auto(self.con, self.root, attempt))
        self.assertEqual(len(seen), 1); self.assertIn('release:fix/x', [a['key'] for a in actions.open_list(self.con)])


class Policy(Base):
    def test_unlicensed_and_review(self):
        (self.root/'series'/'giay_phep.json').write_text('{"nguon":[{"file":["series/s/a/*"]}]}', 'utf-8')
        self.assertEqual(policy.unlicensed(self.root, ['series/s/a/x.png', 'series/s/b/nhac.mp3', 'core/x.py']), ['series/s/b/nhac.mp3'])
        self.assertEqual(policy.review('x', lambda p: 'đây {"loi": [{"mo_ta": "a", "muc_do": "nang"}]}')[0]['muc_do'], 'nang')
        for reply in ('ổn cả', '{"loi": "không"}'):
            with self.assertRaises(ValueError): policy.review('x', lambda p: reply)


class Bench(Base):
    def test_sets_run_with_a_fake_runner(self):
        r = agent_bench.run(self.con, 'script', lambda text: not any(w in text for w in ('Coca', 'xăng', 'ngu và bẩn')))
        self.assertEqual((r['score'], r['verdict']), (1.0, 'BASELINE'))
        self.assertEqual(agent_bench.run(self.con, 'script', lambda text: True)['verdict'], 'WORSE')


if __name__ == '__main__':
    unittest.main()
