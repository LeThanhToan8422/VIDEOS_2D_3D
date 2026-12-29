"""đo kết quả sau khi làm, thử nghiệm của họp, ưu tiên và lọc trùng"""
from unittest import mock
import datetime as dt, pathlib, tempfile, unittest
from core import actions, analytics, chat, db, followup, outcomes, routines

D0 = dt.date(2026, 3, 1)


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.root = pathlib.Path(tmp.name)
        self.con = db.connect(self.root/'x.db'); self.addCleanup(self.con.close)
        self.put('s:ep00-s1', -40, 1)                              # ngày đầu thu số: bài có sẵn, không tính

    def put(self, item, day, views):
        for age in (0, 2, 3):
            self.con.execute('INSERT OR IGNORE INTO metrics VALUES(?,?,?,?,?,?,?,?)', ('youtube', item, (D0 + dt.timedelta(days=day + age)).isoformat(), views, None, None, None, 't'))

    def done(self, key, title):
        actions.add(self.con, key, title, 'engineer'); actions.close(self.con, key, 'xong')
        self.con.execute('UPDATE actions SET closed_at=? WHERE key=?', (D0.isoformat() + 'T00:00:00+00:00', key))


class Outcome(Base):
    def test_waits_then_judges_and_opens_review_when_worse(self):
        self.done('todo:s:a', 'đổi cách mở đầu')
        for i in range(3): self.put(f's:ep01-s{i}', -10, 400); self.put(f's:ep02-s{i}', 1, 100)
        self.assertEqual(outcomes.review(self.con, D0 + dt.timedelta(days=3)), [])                 # chưa đủ ngày
        self.assertEqual(outcomes.review(self.con, D0 + dt.timedelta(days=10)), [('đổi cách mở đầu', 'KÉM HƠN')])
        self.assertEqual(outcomes.review(self.con, D0 + dt.timedelta(days=11)), [])                # mỗi việc đo một lần
        self.assertTrue(any(a['key'].startswith('meeting:review:') for a in actions.open_list(self.con)))
        self.assertIn('KÉM HƠN', '\n'.join(followup.report(self.con)))

    def test_too_little_data_is_not_guessed(self):
        self.done('todo:s:a', 'x'); self.put('s:ep01-s1', -10, 400)
        self.assertEqual(outcomes.review(self.con, D0 + dt.timedelta(days=10)), [])
        self.assertEqual(outcomes.review(self.con, D0 + dt.timedelta(days=31)), [('x', 'CHƯA ĐỦ DỮ LIỆU')])


class Trial(Base):
    def test_meeting_trial_becomes_experiment_on_unbuilt_episodes(self):
        trial = {'noi_dung': 'mở bằng cảnh éo le', 'tu_tap': 'ep05'}
        self.assertIsNone(outcomes.register(self.con, 's', {'noi_dung': 'thiếu tập'}, 11))
        self.assertIsNotNone(outcomes.register(self.con, 's', trial, 11))                          # tập đã dựng thì dời tới tập còn đổi được
        self.assertIsNone(outcomes.register(self.con, 's', trial, 11))                             # một thử nghiệm một lúc
        for i in range(3): self.put(f's:ep10-s{i}', -5, 100); self.put(f's:ep11-s{i}', 5, 300)
        done = analytics.evaluate(self.con, (dt.date.today() + dt.timedelta(days=1)).isoformat())
        self.assertEqual([d for _, d in done], ['ADOPT'])


class Priority(Base):
    def test_duplicate_skipped_and_important_first(self):
        d = self.root/'series'/'s'/'publish'/'meetings'; d.mkdir(parents=True)
        (d/'backlog.md').write_text('- [ ] (2026-01-01) [P3] Lưu view mỗi video mốc 48 giờ\n- [ ] (2026-01-02) [P1] Gắn nhãn mở đầu cho short\n'
                                    '- [ ] (2026-01-03) [P2] Lưu view mỗi video ở mốc 48 giờ\n', 'utf-8')
        followup.sync(self.con, self.root)
        self.assertEqual(len(actions.open_list(self.con)), 2)
        self.assertIn('Gắn nhãn', followup.pick(self.con)['title'])


class Office(Base):
    def test_company_loop_never_builds_or_publishes(self):
        self.assertFalse({'backup', 'verify', 'strategy'} & set(routines.COMPANY))

    def test_minutes_visible_to_office_and_boss(self):
        (self.root/'meetings').mkdir(); (self.root/'meetings'/'2026-03-01.md').write_text('# Họp\ntoken=abc123456789', 'utf-8')
        got = chat.Chat(self.root/'x.db', self.root, self.root).meetings()
        self.assertEqual(got['minutes'][0]['name'], '2026-03-01'); self.assertNotIn('abc123456789', got['minutes'][0]['text'])
        with mock.patch.object(chat, 'exe', return_value='claude'): self.assertIn('--add-dir', chat.command_line(None))
