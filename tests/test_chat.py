"""chat với Sếp: chỉ lệnh trong danh sách được chạy, khóa bí mật bị che, trang khác không gửi được lệnh"""
from unittest import mock
import http.server, json, pathlib, sys, tempfile, threading, unittest, urllib.error, urllib.request
from core import chat, db

sys.path[:0] = [str(chat.ROOT/'engine'), str(chat.ROOT/'series'/'tay_du_ky'/'tools')]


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
        for ep in ('ep01', 'ep02', 'ep03'): (sd/'episodes'/ep).mkdir(parents=True)
        (sd/'output').mkdir(); (sd/'output'/'ep01_FULL.mp4').write_bytes(b'x')
        (sd/'publish').mkdir(); (sd/'publish'/'state.json').write_text(json.dumps({'ep02-full': {'youtube': {'state': 'uploaded'}}}), 'utf-8')
        self.assertIn('FULL', self.do(lenh='render', tap='s:ep01'))
        self.assertIn('đã đăng', self.do(lenh='render', tap='s:ep02'))
        self.assertIn('đã xếp', self.do(lenh='render', tap='s:ep03'))


class Talk(Base):
    def chat(self, replies):
        self.prompts = []; queue = list(replies)
        def ask(prompt, session):
            self.prompts.append(prompt); return queue.pop(0), 'phien-1'
        return chat.Chat(self.root/'x.db', self.root, self.root, ask, self.run_cli)

    def test_command_result_goes_back_and_secrets_are_hidden(self):
        c = self.chat(['Để tôi xem.\n```viec\n[{"lenh": "status"}]\n```', 'Xong. token=abc123456789'])
        self.assertIsNone(c.send('tình hình?', wait=True))
        said = [(m['who'], m['text']) for m in c.view()['messages']]
        self.assertEqual([w for w, _ in said], ['ban', 'sep', 'viec', 'sep'])
        self.assertIn('ok status', self.prompts[1])
        self.assertNotIn('abc123456789', said[-1][1])
        self.assertEqual(chat.Chat(self.root/'x.db', self.root).data['session'], 'phien-1')

    def test_stops_after_rounds(self):
        c = self.chat(['```viec\n[{"lenh": "status"}]\n```'] * 10)
        c.send('lặp đi', wait=True)
        self.assertEqual(len(self.prompts), chat.ROUNDS)

    def test_cli_is_read_only(self):
        with mock.patch.object(chat, 'exe', return_value='claude'): line = chat.command_line('abc')     # máy kiểm tự động không cài Claude Code
        self.assertIn('--restricted', line)
        self.assertEqual(line[line.index('--tools') + 1], 'Read,Glob,Grep')


class Page(unittest.TestCase):
    """máy chủ thật trên cổng tạm"""
    @classmethod
    def setUpClass(cls):
        import office_view
        cls.view = office_view
        cls.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), office_view.Viewer)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f'http://127.0.0.1:{cls.server.server_address[1]}'

    @classmethod
    def tearDownClass(cls): cls.server.shutdown(); cls.server.server_close()

    def status(self, path, data=None, **headers):
        try:
            with urllib.request.urlopen(urllib.request.Request(self.base + path, data=data, headers=headers), timeout=10) as r: return r.status, r.read()
        except urllib.error.HTTPError as e: return e.code, b''

    def test_page_has_chat_and_outsiders_are_refused(self):
        code, page = self.status('/'); self.assertEqual(code, 200); self.assertIn(b'/chat.js', page)
        body = b'{"text": ""}'; good = {'X-Chill-Token': self.view.TOKEN, 'Content-Type': 'application/json'}
        self.assertEqual(self.status('/chat', body, **good)[0], 200)
        self.assertEqual(self.status('/chat', body, **{**good, 'X-Chill-Token': 'sai'})[0], 403)
        self.assertEqual(self.status('/chat', body, **{**good, 'Origin': 'http://evil.example'})[0], 403)
        self.assertEqual(self.status('/chat', body, **{**good, 'Host': 'evil.example'})[0], 403)
        self.assertEqual(self.status('/', Host='evil.example')[0], 403)
        self.assertEqual(self.status('/api/do', body, **good)[0], 403)
