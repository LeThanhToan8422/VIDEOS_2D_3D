"""Sếp xử việc: chỉ lệnh trong danh sách được chạy, và CLI chỉ được đọc"""
from unittest import mock
import json, pathlib, tempfile, unittest
from core import chat, db


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.root = pathlib.Path(tmp.name); self.ran = []
        self.con = db.connect(self.root/'x.db'); self.addCleanup(self.con.close)

    def run_cli(self, *args):
        self.ran.append(args); return 'ok ' + args[0]


class Commands(Base):
    def do(self, **item): return chat.perform(self.con, item, self.root, self.run_cli)

    def test_only_listed_commands_and_valid_arguments(self):
        for bad in ('publish', 'backup', 'autostart', 'rollback', 'run', 'rm -rf .', ''):
            self.assertIn('không được phép', self.do(lenh=bad))
        self.do(lenh='release', nhanh='master'); self.do(lenh='release', nhanh='fix/a --force'); self.do(lenh='repair', ma='A B', ghi_chu='x')
        self.assertEqual(self.ran, [])
        self.do(lenh='status'); self.do(lenh='release', nhanh='fix/loi-1')
        self.assertEqual(self.ran, [('status',), ('release', 'fix/loi-1')])

    def test_never_redo_finished_or_posted_episode(self):
        sd = self.root/'series'/'s'
        for ep in ('ep01', 'ep02', 'ep03'): (sd/ep).mkdir(parents=True)
        (sd/'output').mkdir(); (sd/'output'/'ep01_FULL.mp4').write_bytes(b'x')
        (sd/'publish').mkdir(); (sd/'publish'/'state.json').write_text(json.dumps({'ep02-full': {'youtube': {'state': 'uploaded'}}}), 'utf-8')
        self.assertIn('FULL', self.do(lenh='render', tap='s:ep01'))
        self.assertIn('đã đăng', self.do(lenh='render', tap='s:ep02'))
        self.assertIn('đã xếp', self.do(lenh='render', tap='s:ep03'))

    def test_cli_is_read_only(self):
        with mock.patch.object(chat, 'exe', return_value='claude'): line = chat.command_line('abc')     # máy kiểm tự động không cài Claude Code
        self.assertIn('--restricted', line)
        self.assertEqual(line[line.index('--tools') + 1], 'Read,Glob,Grep')


if __name__ == '__main__': unittest.main()
