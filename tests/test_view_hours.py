import datetime as dt, json, pathlib, tempfile, unittest
from core import analytics, db, routines

DUE = dt.datetime(2026, 12, 24, 8, 45, tzinfo=dt.timezone.utc)


class ViewHours(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name); self.con = db.connect(self.root/'c.db')
        pub = self.root/'series'/'s'/'publish'; pub.mkdir(parents=True); (pub.parent/'series.json').write_text('{}', 'utf-8')
        due = '2026-12-24T08:45:00.000Z'
        (pub/'state.json').write_text(json.dumps({'days': {}, 'ep01-s1': {
            'youtube': {'state': 'uploaded', 'id': 'y'}, 'facebook': {'state': 'queued', 'id': 'f', 'dueAt': due},
            'tiktok': {'state': 'queued', 'id': 't', 'dueAt': due}}}), 'utf-8')

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def take(self, hours, views, broken=()):
        def fetch(platform, ids):
            if platform in broken: raise ConnectionError()
            return {i: views for i in ids}
        return analytics.hourly(self.con, self.root, DUE + dt.timedelta(hours=hours), fetch)

    def test_marks_for_three_platforms(self):
        for hours, views in ((-1, 0), (1, 5), (47.5, 40), (48.2, 50), (49.2, 60), (168.5, 900)): self.take(hours, views)
        for p in ('youtube', 'facebook', 'tiktok'):
            self.assertEqual(analytics.marks(self.con, p), {'s:ep01-s1': {48: 50, 168: 900}})
            self.assertEqual(analytics.latest(self.con, p), {})        # số theo giờ không lẫn vào số theo ngày
        self.assertIn('tiktok Short mốc 7 ngày sau đăng: trung vị 900 view (1 video, chưa đủ để kết luận)', analytics.weekly(self.con)['lines'])

    def test_missed_mark_stays_empty(self):
        self.take(90, 70); self.assertEqual(analytics.marks(self.con, 'youtube'), {})

    def test_one_platform_down_keeps_the_others(self):
        with self.assertRaises(RuntimeError): self.take(48, 7, broken=('youtube',))
        self.assertEqual(analytics.marks(self.con, 'facebook'), {'s:ep01-s1': {48: 7}})

    def test_runs_every_hour(self):
        self.assertEqual(routines.jobs(self.con, self.root)['views_hourly'][0], 1)


if __name__ == '__main__': unittest.main()
