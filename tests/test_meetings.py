"""họp đột xuất: chỉ khi có chuyện mới, mỗi chuyện một lần, gom trong khoảng nghỉ, có trần"""
import datetime as dt, pathlib, tempfile, unittest
from core import actions, config, db, meetings

VN = dt.timezone(dt.timedelta(hours=7))


class Meetings(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.root = pathlib.Path(tmp.name)
        self.con = db.connect(self.root/'x.db'); self.addCleanup(self.con.close)
        self.now = dt.datetime.now(VN)

    def step(self, minutes=0): return meetings.step(self.con, self.root/'m', self.now + dt.timedelta(minutes=minutes), root=self.root)

    def test_only_new_reasons_gap_and_urgent(self):
        self.assertIsNone(self.step())
        db.open_incident(self.con, 2, 'publish', 'a', 'lỗi đăng')
        self.assertIn('lỗi đăng', self.step().read_text('utf-8'))
        self.assertIsNone(self.step(90))                                   # cùng chuyện, không họp lại
        db.open_incident(self.con, 2, 'publish', 'b', 'lỗi nữa'); self.assertIsNone(self.step(1))     # chờ gom
        db.open_incident(self.con, 1, 'disk', 'c', 'hết đĩa'); self.assertIn('lỗi nữa', self.step(2).read_text('utf-8'))   # nặng nhất: họp ngay, kèm chuyện đang chờ
        db.resolve_incident(self.con, 'disk', 'c', 'xong'); self.step(200)
        self.assertEqual(sum('hết đĩa' in a['title'] for a in actions.open_list(self.con)), 0)

    def test_daily_cap(self):
        config.set(self.con, 'meeting.max_per_day', 1, 'ceo', 'x'); config.set(self.con, 'meeting.min_gap_minutes', 0, 'ceo', 'x')
        db.open_incident(self.con, 2, 'x', 'a', 'một'); self.assertIsNotNone(self.step())
        db.open_incident(self.con, 2, 'x', 'b', 'hai'); self.assertIsNone(self.step(5))

    def test_view_swing_needs_enough_data(self):
        day = lambda n: (self.now.date() - dt.timedelta(days=n)).isoformat()
        put = lambda item, views: self.con.execute('INSERT INTO metrics VALUES(?,?,?,?,?,?,?,?)', ('youtube', item, day(2), views, None, None, None, 't'))
        for i in range(5): put(f's:ep01-s{i}', 100)
        self.assertEqual(meetings.swings(self.con, self.now.date()), [])
        put('s:ep02-s1', 900); put('s:ep02-s2', 5)
        self.assertEqual([x[0] for x in meetings.swings(self.con, self.now.date())], ['hot:s:ep02-s1', 'cold:s:ep02-s2'])
