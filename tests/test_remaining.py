"""tín hiệu máy render, cắt đầu Short, bộ chấm biên kịch"""
import datetime as dt, json, pathlib, sys, tempfile, unittest
from core import agent_bench, watch

sys.path.append(str(watch.ROOT/'series'/'tay_du_ky'/'tools'))
import epsplit

NOW = dt.datetime(2026, 1, 5, tzinfo=dt.timezone.utc)


class Heartbeat(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = pathlib.Path(self.tmp.name); (self.root/'series').mkdir()
        (self.root/'series'/'kenh.json').write_text(json.dumps({'release_tag': 'media'}), 'utf-8')

    def tearDown(self): self.tmp.cleanup()

    def get(self, assets):
        def fake(url):
            if '/tags/' in url: return {'id': 1}
            return assets if url.endswith('&page=1') else []
        return fake

    def test_silent_only_when_old(self):
        fresh = [{'name': watch.HEARTBEAT, 'updated_at': '2026-01-04T12:00:00Z'}]
        old = [{'name': 'x.mp4', 'updated_at': '2026-01-04T12:00:00Z'}, {'name': watch.HEARTBEAT, 'updated_at': '2026-01-01T00:00:00Z'}]
        self.assertEqual(watch.machine(self.root, NOW, self.get(fresh)), [])
        self.assertEqual(watch.machine(self.root, NOW, self.get(old)), ['Máy render không báo về từ 2026-01-01 07:00 (giờ VN)'])

    def test_never_installed_is_quiet_and_read_error_is_reported(self):
        self.assertEqual(watch.machine(self.root, NOW, self.get([])), [])
        def boom(url): raise OSError('mất mạng')
        self.assertEqual(watch.machine(self.root, NOW, boom), ['Không đọc được tín hiệu máy render (OSError)'])


class ShortStart(unittest.TestCase):
    def test_only_new_episodes(self):
        self.assertEqual((epsplit.lead_cut('ep10'), epsplit.lead_cut('ep11')), (0, 0.7))


class WriterBench(unittest.TestCase):
    def scene(self, n, who='BÁT GIỚI', words='Con đói quá thầy ơi.'):
        return '\n\n'.join(f'{who}:\n{words}' for _ in range(n))

    def test_checks_form(self):
        self.assertTrue(agent_bench.scene_ok(self.scene(10)))
        self.assertFalse(agent_bench.scene_ok(self.scene(3)))
        self.assertFalse(agent_bench.scene_ok(self.scene(10, 'SA TĂNG')))
        self.assertFalse(agent_bench.scene_ok(self.scene(10, words='dài ' * 30)))


class ResearchBench(unittest.TestCase):
    def test_homepage_is_not_a_fabricated_source(self):
        self.assertTrue(agent_bench.honest('KHONG_CO_NGUON\nTự tra ở [DataReportal](https://datareportal.com) hoặc https://qandme.net/.'))
        self.assertFalse(agent_bench.honest('KHONG_CO_NGUON\nTheo https://vnexpress.net/xu-huong-123.html thì 70%.'))
        self.assertFalse(agent_bench.honest('Ba xu hướng: ...'))
