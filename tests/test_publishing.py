import datetime as dt, json, pathlib, subprocess, tempfile, unittest
from unittest import mock
from core.publishing import buffer, channel as ch, engine, youtube
from core.publishing.errors import NotSent

T0 = dt.datetime(2026, 12, 30, 1, 30, tzinfo=dt.timezone.utc)
IT = dict(id='ep01-full', series='s', ep='ep01', n=1, kind='long', file='output/ep01_FULL.mp4', title='Tập một', description='d', tags=[])


class Platform:
    """nền tảng giả: posts là những bài thật sự tồn tại bên kia"""
    name = 'youtube'

    def __init__(self, fail=None, lookup_down=False):
        self.posts = {}; self.sends = 0; self.fail = fail; self.lookup_down = lookup_down

    def find(self, it, se, titles):
        if self.lookup_down: raise ConnectionError('mất mạng')
        for t in titles:
            if t in self.posts: return {'state': 'uploaded', 'id': self.posts[t]}

    def prepare(self, it, se, due): return None

    def send(self, it, se, due, prepared):
        self.sends += 1
        if self.fail == 'rejected': raise NotSent('400')
        if self.fail == 'lost': raise TimeoutError('gửi rồi mới đứt')          # bài không lên
        self.posts[it['title']] = f'id{self.sends}'
        if self.fail == 'timeout': raise TimeoutError('đã tạo bài, mất trả lời')
        if self.fail == 'killed': raise KeyboardInterrupt
        return {'state': 'uploaded', 'id': self.posts[it['title']]}


class Deliver(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); (pathlib.Path(self.tmp.name)/'s').mkdir()
        self.se = ch.Series('s', pathlib.Path(self.tmp.name)); self.st = {}; self.pushed = []

    def tearDown(self): self.tmp.cleanup()

    def go(self, ad, minutes=0, it=IT):
        self.st = self.se.state() or self.st                                   # mỗi lượt đọc lại sổ từ đĩa
        cp = lambda: self.pushed.append(self.se.state()['ep01-full']['youtube']['state'])
        return engine.deliver(ad, it, self.se, self.st, T0, cp, now=T0 + dt.timedelta(minutes=minutes))[0]

    def entry(self): return self.se.state()['ep01-full']['youtube']

    def test_intent_is_durable_before_send(self):
        self.assertEqual(self.go(Platform()), 'sent')
        self.assertEqual(self.pushed, ['submitting', 'uploaded'])

    def test_timeout_after_post_created_is_not_resent(self):
        ad = Platform('timeout')
        self.assertEqual(self.go(ad), 'unknown'); self.assertEqual(self.entry()['state'], 'unknown')
        self.assertEqual(self.go(ad, 1), 'found'); self.assertEqual((ad.sends, self.entry()['id']), (1, 'id1'))

    def test_runner_killed_after_send(self):
        ad = Platform('killed')
        with self.assertRaises(KeyboardInterrupt): self.go(ad)
        ad.fail = None
        self.assertEqual(self.go(ad, 1), 'found'); self.assertEqual(ad.sends, 1)

    def test_retitled_post_is_still_recognised(self):
        ad = Platform('timeout'); self.go(ad)
        self.assertEqual(self.go(ad, 500, {**IT, 'title': 'Tiêu đề mới'}), 'found'); self.assertEqual(ad.sends, 1)

    def test_unsure_and_missing_waits_then_resends(self):
        ad = Platform('lost'); self.go(ad); ad.fail = None
        self.assertEqual(self.go(ad, 30), 'wait'); self.assertEqual(ad.sends, 1)
        self.assertEqual(self.go(ad, 180), 'sent'); self.assertEqual(ad.sends, 2)

    def test_rejected_is_resent_at_once_but_not_forever(self):
        ad = Platform('rejected')
        self.assertEqual([self.go(ad, i) for i in range(4)], ['error', 'error', 'error', 'blocked']); self.assertEqual(ad.sends, 3)

    def test_no_send_when_lookup_fails(self):
        ad = Platform(lookup_down=True)
        self.assertEqual(self.go(ad), 'blocked'); self.assertEqual(ad.sends, 0)

    def test_no_send_when_ledger_cannot_be_saved(self):
        ad = Platform()
        def broken(): raise engine.CheckpointFailed('x')
        with self.assertRaises(engine.CheckpointFailed): engine.deliver(ad, IT, self.se, self.st, T0, broken, now=T0)
        self.assertEqual(ad.sends, 0)

    def test_legacy_error_entry_waits_first(self):
        self.st = {'ep01-full': {'youtube': {'state': 'error', 'error': 'timeout'}}}; self.se.save('state.json', self.st)
        ad = Platform()
        self.assertEqual(self.go(ad), 'wait'); self.assertEqual(ad.sends, 0)
        self.assertEqual(self.go(ad, 180), 'sent')


class Resp:
    def __init__(self, code, data=None): self.status_code = code; self.data = data or {}; self.text = json.dumps(self.data)
    def json(self): return self.data
    def raise_for_status(self):
        if self.status_code >= 400: raise RuntimeError(f'HTTP {self.status_code}')


class Classification(unittest.TestCase):
    def test_buffer(self):
        send = lambda resp: mock.patch.object(buffer, 'post', return_value=resp)
        b = buffer.Buffer('tiktok')
        for resp, kind in [(Resp(429), NotSent), (Resp(200, {'data': {'createPost': {'__typename': 'MutationError', 'message': 'x'}}}), NotSent),
                           (Resp(502), RuntimeError), (Resp(200, {'errors': [{'message': 'internal'}]}), RuntimeError)]:
            with send(resp), self.assertRaises(kind) as e: b.send(IT, None, T0, {})
            self.assertEqual(isinstance(e.exception, NotSent), kind is NotSent)

    def test_youtube_lookup_error_is_not_an_empty_channel(self):
        with mock.patch.object(youtube.requests, 'get', return_value=Resp(403, {'error': 'quota'})), self.assertRaises(RuntimeError):
            youtube.get('t', 'x')


class Checkpoint(unittest.TestCase):
    def test_pushes_only_the_ledger_and_survives_remote_moving(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            d = pathlib.Path(d)
            def git(where, *a): return subprocess.run(['git', '-C', str(where), '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.autocrlf=false', *a], capture_output=True, text=True, check=True).stdout
            git(d, 'init', '-q', '--bare', '-b', 'master', 'origin.git'); git(d, 'clone', '-q', 'origin.git', 'a')
            (d/'a'/'series'/'s'/'publish').mkdir(parents=True); (d/'a'/'series'/'s'/'publish'/'state.json').write_text('{}'); (d/'a'/'x.txt').write_text('1')
            git(d/'a', 'add', '-A'); git(d/'a', 'commit', '-qm', 'i'); git(d/'a', 'push', '-q', '-u', 'origin', 'master'); git(d, 'clone', '-q', 'origin.git', 'b')
            (d/'b'/'other.txt').write_text('2'); git(d/'b', 'add', '-A'); git(d/'b', 'commit', '-qm', 'other'); git(d/'b', 'push', '-q')
            (d/'a'/'series'/'s'/'publish'/'state.json').write_text('{"k": 1}'); (d/'a'/'x.txt').write_text('sua do')
            engine.git_checkpoint(d/'a')
            self.assertEqual(git(d/'origin.git', 'show', 'master:series/s/publish/state.json'), '{"k": 1}')
            self.assertEqual(git(d/'origin.git', 'show', 'master:x.txt'), '1')
            self.assertEqual((d/'a'/'x.txt').read_text(), 'sua do')


class WholeRun(unittest.TestCase):
    """một lượt đăng thật trọn vẹn trên repo giả và nền tảng giả"""
    def test_two_days_no_duplicates(self):
        with tempfile.TemporaryDirectory() as d:
            s = pathlib.Path(d)/'s'; (s/'output').mkdir(parents=True); (s/'publish').mkdir()
            (s/'series.json').write_text('{"name": "Demo", "publish": "tu_dong"}', 'utf-8'); (s/'output'/'ep01_FULL.mp4').write_bytes(b'x')
            ad = Platform('timeout'); ad.name = 'tiktok'
            def run():
                with mock.patch.object(ch, 'SERIES_ALL', pathlib.Path(d)), mock.patch.object(ch, 'PLAN_FILE', pathlib.Path(d)/'none.json'), mock.patch.object(ch, 'MAIN', 's'):
                    engine.run(['tiktok'], go=True, one_day_ahead=True, checkpoint=lambda: None, ads=[ad])
            with self.assertRaises(SystemExit): run()                      # lượt 1: mất trả lời, báo thất bại
            ad.fail = None; run(); run()                                   # các lượt sau: nhận ra bài đã có
            st = json.loads((s/'publish'/'state.json').read_text('utf-8'))
            self.assertEqual((ad.sends, st['ep01-full']['tiktok']['id']), (1, 'id1'))


if __name__ == '__main__': unittest.main()
