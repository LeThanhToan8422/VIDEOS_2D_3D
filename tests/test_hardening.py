"""quyền ở backend, trần ngân sách, ngắt mạch, kế hoạch, bộ nhớ, riêng tư, áp bản sửa, watchdog GitHub"""
import json, pathlib, subprocess, sys, tempfile, unittest
from core import actions, agents, breaker, budget, config, db, memory, privacy, release, watch


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name)
        self.con = db.connect(self.root/'c.db'); agents.seed(self.con)

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def open_incidents(self, sub): return self.con.execute('SELECT count(*) FROM incidents WHERE subsystem=? AND resolved_at IS NULL', (sub,)).fetchone()[0]


class Permissions(Base):
    def test_only_named_roles(self):
        agents.require(self.con, 'ceo', 'approve.content'); agents.require(self.con, 'orchestrator', 'approve.content'); agents.require(self.con, 'owner', 'decide')
        for actor, action in (('writer', 'approve.content'), ('orchestrator', 'decide'), ('ai_la', 'decide')):
            with self.assertRaises(PermissionError): agents.require(self.con, actor, action)
        self.con.execute("UPDATE agents SET enabled=0 WHERE agent_id='ceo'")
        with self.assertRaises(PermissionError): agents.require(self.con, 'ceo', 'decide')


class Budget(Base):
    def test_monthly_role_and_warning(self):
        config.set(self.con, 'budget.monthly_calls', 5, 'owner', 'x'); config.set(self.con, 'budget.role_daily_calls', {'qa': 1}, 'owner', 'x')
        for _ in range(4): budget.record(self.con, 'writer')
        self.assertIsNone(budget.over(self.con)); budget.warn(self.con); self.assertEqual(self.open_incidents('budget'), 1)
        self.assertIsNone(budget.over(self.con, 'qa')); budget.record(self.con, 'qa')
        self.assertIn('tháng này', budget.over(self.con)); self.assertIsNotNone(budget.over(self.con, 'qa'))


class Breaker(Base):
    def test_opens_after_three_and_recovers(self):
        self.assertEqual([breaker.fail(self.con, 'claude', 'x', 1000) for _ in range(4)], [0, 0, 600, 1200])
        self.assertEqual(breaker.wait(self.con, 'claude', 1000), 1200); self.assertEqual(self.open_incidents('provider'), 1)
        self.assertEqual(breaker.wait(self.con, 'claude', 3000), 0)
        breaker.ok(self.con, 'claude'); self.assertEqual(self.open_incidents('provider'), 0)


class Plan(Base):
    def test_one_open_action_per_key(self):
        self.assertTrue(actions.add(self.con, 'k', 'làm', 'writer')); self.assertFalse(actions.add(self.con, 'k', 'làm', 'writer'))
        self.assertEqual(len(actions.open_list(self.con)), 1); self.assertTrue(actions.close(self.con, 'k', 'xong'))
        self.assertEqual(actions.open_list(self.con), [])


class Memory(Base):
    def test_source_required_supersede_and_brief(self):
        with self.assertRaises(ValueError): memory.add(self.con, 'winning', 'fact', 'a', ' ')
        low = memory.add(self.con, 'winning', 'recommendation', 'đoán', 'một video')
        self.assertEqual(memory.brief(self.con), '')
        memory.supersede(self.con, low, 'vào thẳng tình huống', '14 Short', 'vừa')
        self.assertIn('vào thẳng tình huống', memory.brief(self.con)); self.assertNotIn('đoán', memory.brief(self.con))
        self.assertEqual(memory.current(self.con)[0]['version'], 2)


class Privacy(Base):
    def test_patterns_without_false_alarm(self):
        self.assertEqual(privacy.scan('gọi 0912 345 678 hoặc a.b@mail.com'), ['email', 'số điện thoại'])
        self.assertEqual(privacy.scan('Năm 2026, 500 lạng vàng, cảnh 0.5 giây, 10000000000'), [])


class Release(Base):
    def setUp(self):
        super().setUp(); self.repo = self.root/'repo'; (self.repo/'tests').mkdir(parents=True)
        self.git('init', '-q', '-b', 'main'); self.git('config', 'user.name', 't'); self.git('config', 'user.email', 't@localhost'); self.git('config', 'core.autocrlf', 'false')
        self.commit({'app.py': 'X = 1\n', 'tests/t.py': '1\n'}, 'gốc')

    def git(self, *a): return release.git(self.repo, *a)

    def commit(self, files, msg):
        for n, text in files.items(): (self.repo/n).write_text(text, 'utf-8')
        self.git('add', '-A'); self.git('commit', '-qm', msg)

    def branch(self, name, files):
        self.git('checkout', '-qb', name); self.commit(files, name); self.git('checkout', '-q', 'main')

    def apply(self, name): return release.apply(self.con, name, self.repo, test_cmd=[sys.executable, '-c', 'import app; assert app.X == 2'])

    def test_apply_then_rollback(self):
        self.branch('fix', {'app.py': 'X = 2\n', 'tests/t.py': '2\n'})
        result, _, base = self.apply('fix'); self.assertEqual(result, 'APPLIED'); self.assertIn('2', (self.repo/'app.py').read_text())
        release.rollback(self.con, base, self.repo); self.assertIn('1', (self.repo/'app.py').read_text())

    def test_failing_or_forbidden_change_nothing(self):
        head = self.git('rev-parse', 'HEAD')
        self.branch('bad', {'app.py': 'X = 3\n', 'tests/t.py': '3\n'})
        self.branch('syntax', {'app.py': 'X = (\n', 'tests/t.py': '4\n'})
        self.branch('notest', {'app.py': 'X = 2\n'})
        for name in ('bad', 'syntax', 'notest'): self.assertEqual(self.apply(name)[0], 'REJECTED', name)
        self.assertEqual(self.git('rev-parse', 'HEAD'), head)


class Watch(Base):
    def test_no_schedule_and_errors_written_once(self):
        pub = self.root/'series'/'s'/'publish'; pub.mkdir(parents=True); (self.root/'series'/'s'/'series.json').write_text('{}')
        (pub/'state.json').write_text(json.dumps({'days': {'ep01': '2026-01-02'}, 'ep01-full': {'tiktok': {'state': 'error'}}}))
        self.assertEqual(watch.check(self.root, '2026-01-01'), ['s ep01-full tiktok: error'])
        self.assertEqual(len(watch.check(self.root, '2026-01-02')), 2)
        self.assertTrue(watch.write(self.root, '2026-01-02')); self.assertFalse(watch.write(self.root, '2026-01-02'))


if __name__ == '__main__':
    unittest.main()
