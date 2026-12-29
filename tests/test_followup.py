"""việc họp giao phải được làm: có người làm, chỉ đóng khi có bằng chứng, không tự biến mất"""
import pathlib, tempfile, unittest
from unittest import mock
from core import actions, ceo, config, db, followup, release


class Follow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.root = pathlib.Path(tmp.name)
        self.con = db.connect(self.root/'x.db'); self.addCleanup(self.con.close)
        config.set(self.con, 'ceo.use_claude', True, 'owner', 'x'); config.set(self.con, 'repair.enabled', True, 'owner', 'x')
        d = self.root/'series'/'s'/'publish'/'meetings'; d.mkdir(parents=True); self.file = d/'backlog.md'
        self.file.write_text('- [ ] (2026-01-01) Lưu view mốc 48 giờ\n', 'utf-8')

    def row(self): return self.con.execute("SELECT * FROM actions WHERE key LIKE 'todo:%'").fetchone()

    def test_boss_of_company_does_not_close_meeting_work(self):
        followup.sync(self.con, self.root); ceo.step(self.con)
        self.assertEqual(self.row()['status'], 'OPEN')

    def test_staged_is_not_done_until_merged(self):
        calls = []
        fix = lambda *a: (calls.append(1), ('STAGED', 'ok', 'fix/a'))[1]
        self.assertEqual(followup.step(self.con, self.root, fix=fix)[1], 'STAGED')
        self.assertEqual(self.row()['status'], 'OPEN'); self.assertIn('- [ ]', self.file.read_text('utf-8'))
        self.assertIsNone(followup.step(self.con, self.root, fix=fix)); self.assertEqual(len(calls), 1)     # không làm lại
        self.assertIn('chờ gộp', followup.report(self.con)[0])

    def test_auto_release_closes_and_ticks_the_file(self):
        config.set(self.con, 'followup.auto_release', True, 'owner', 'x')
        with mock.patch.object(release, 'apply', lambda *a: ('APPLIED', 'đạt', 'abc')):
            followup.step(self.con, self.root, fix=lambda *a: ('STAGED', 'ok', 'fix/a'))
        self.assertEqual(self.row()['status'], 'DONE'); self.assertIn('- [x]', self.file.read_text('utf-8'))
        self.assertIn('XONG', followup.report(self.con)[0])

    def test_failed_twice_is_blocked_with_reason(self):
        fix = lambda *a: ('REJECTED', 'test không qua', None)
        self.assertEqual(followup.step(self.con, self.root, fix=fix)[1], 'RETRY')
        self.assertEqual(followup.step(self.con, self.root, fix=fix)[1], 'BLOCKED')
        self.assertIn('KẸT', followup.report(self.con)[0]); self.assertIn('test không qua', followup.report(self.con)[0])

    def test_done_needs_a_command_as_evidence(self):
        self.file.write_text('', 'utf-8'); actions.add(self.con, 'weekly:x', 'xem lại số liệu', 'analyst')
        self.assertEqual(followup.step(self.con, self.root, ask=lambda p, s: ('XONG: tôi nghĩ là ổn', 'p'))[1], 'RETRY')
        replies = iter(['```viec\n[{"lenh": "status"}]\n```', 'XONG: trạng thái ghi 0 lỗi'])
        out = followup.step(self.con, self.root, ask=lambda p, s: (next(replies), 'p'), run=lambda *a: '0 lỗi')
        self.assertEqual(out[1], 'DONE')

    def test_dirty_tree_waits_then_merges_without_redoing(self):
        config.set(self.con, 'followup.auto_release', True, 'owner', 'x'); calls = []
        fix = lambda *a: (calls.append(1), ('STAGED', 'ok', 'fix/a'))[1]
        with mock.patch.object(release, 'apply', lambda *a: ('REJECTED', 'không fast-forward được: còn sửa dở', 'b')):
            self.assertEqual(followup.step(self.con, self.root, fix=fix)[1], 'STAGED')
        self.assertEqual(self.row()['status'], 'OPEN')
        with mock.patch.object(release, 'apply', lambda *a: ('APPLIED', 'đạt', 'b')): followup.step(self.con, self.root, fix=fix)
        self.assertEqual(self.row()['status'], 'DONE'); self.assertEqual(len(calls), 1)
