"""tín hiệu máy render, cắt đầu Short, bộ chấm biên kịch"""
import datetime as dt, json, pathlib, sys, tempfile, unittest
from unittest import mock
from core import agent_bench, budget, config, db, release, watch
from core.publishing import channel as ch, engine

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


class PublishBreaker(unittest.TestCase):
    def sends(self, outcome, note='x'):
        calls = []
        def deliver(ad, it, *a):
            calls.append(it['id']); return outcome, note
        items = [(dict(id=f'ep0{n}-full', ep=f'ep0{n}', series='s', title='t'), dt.date(2026, 1, n)) for n in range(1, 7)]
        with tempfile.TemporaryDirectory() as d:
            s = pathlib.Path(d)/'s'; s.mkdir(); (s/'series.json').write_text('{"name": "Demo", "publish": "tu_dong"}', 'utf-8')
            ad = mock.Mock(); ad.name = 'tiktok'
            with mock.patch.object(ch, 'SERIES_ALL', pathlib.Path(d)), mock.patch.object(ch, 'PLAN_FILE', pathlib.Path(d)/'none.json'), mock.patch.object(ch, 'MAIN', 's'), \
                    mock.patch.object(ch, 'pending', lambda *a: [1]), mock.patch.object(ch, 'schedule', lambda *a: items), mock.patch.object(ch, 'when', lambda it, day: dt.datetime(2026, 1, 1, tzinfo=ch.VN)), \
                    mock.patch.object(engine, 'deliver', deliver):
                try: engine.run(['tiktok'], go=True, checkpoint=lambda: None, ads=[ad])
                except SystemExit: pass
        return len(calls)

    def test_stops_only_when_the_platform_fails(self):
        self.assertEqual(self.sends('error'), 3)
        self.assertEqual(self.sends('blocked', 'không đối chiếu được: mất mạng'), 3)
        self.assertEqual(self.sends('blocked', 'đã thử 5 lần, cần xem tay'), 6)
        self.assertEqual(self.sends('sent'), 6)


class TypeCheck(unittest.TestCase):
    def test_only_core_changes_and_catches_wrong_type(self):
        with tempfile.TemporaryDirectory() as d:
            tree = pathlib.Path(d)/'tree'; (tree/'core').mkdir(parents=True)
            (tree/'core'/'__init__.py').write_text('', 'utf-8'); (tree/'core'/'a.py').write_text('x: int = "chữ"\n', 'utf-8')
            self.assertIsNone(release.typecheck(tree, ['series/x.py']))
            self.assertIn('kiểm kiểu', release.typecheck(tree, ['core/a.py']))


class EpisodeBudget(unittest.TestCase):
    def test_cap_counts_only_that_episode(self):
        with tempfile.TemporaryDirectory() as d:
            con = db.connect(pathlib.Path(d)/'x.db')
            try:
                config.set(con, 'budget.episode_calls', 2, 'owner', 'x')
                with mock.patch.dict('os.environ', {'CHILL_EPISODE': 's:ep01'}):
                    budget.record(con, 'qa'); self.assertIsNone(budget.over(con))
                    budget.record(con, 'qa'); self.assertIn('s:ep01', budget.over(con))
                with mock.patch.dict('os.environ', {'CHILL_EPISODE': 's:ep02'}): self.assertIsNone(budget.over(con))
            finally: con.close()
