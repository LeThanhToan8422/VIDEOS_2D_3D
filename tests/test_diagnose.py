"""chẩn đoán điểm nghẽn: chọn một chỗ yếu nhất bằng số đo, giao một việc, đo lại chỉ trên dữ liệu mới"""
import datetime as dt, json, pathlib, tempfile, unittest
from core import actions, db, diagnose


class Diagnose(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); root = pathlib.Path(self.tmp.name)
        self.root = root; self.work = root/'work'; self.out = self.work/'meetings'; self.work.mkdir()
        self.con = db.connect(root/'x.db'); self.day = dt.date(2026, 3, 2)

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def closed(self, n, status):
        for i in range(n):
            actions.add(self.con, f'k{status}{i}{len(self.con.execute("select 1 from actions").fetchall())}', 't', 'engineer')
        self.con.execute("UPDATE actions SET status=?, closed_at=? WHERE status='OPEN' AND key LIKE 'k%'", (status, f'{self.day}T01:00:00+00:00'))

    def go(self, day): return diagnose.run(self.con, self.out, self.root, self.work, day)

    def test_picks_one_weak_spot_and_opens_one_task(self):
        self.closed(3, 'DONE'); self.closed(3, 'STUCK')
        text = self.go(self.day).read_text('utf-8')
        self.assertIn('Điểm nghẽn tuần này:** % việc đã đóng bị KẸT', text)
        self.assertEqual(diagnose.opened(self.con)['truoc'], 50)
        self.assertEqual(len([a for a in actions.open_list(self.con) if a['key'].startswith('meeting:diagnose:')]), 1)
        self.assertIsNone(self.go(self.day + dt.timedelta(days=1)))          # cùng tuần: không làm lại
        self.assertIn('Chưa mở khoản mới', self.go(self.day + dt.timedelta(days=7)).read_text('utf-8'))

    def test_too_few_samples_is_not_a_finding(self):
        self.closed(2, 'STUCK')
        self.assertIn('Không chọn được điểm nghẽn', self.go(self.day).read_text('utf-8'))
        self.assertIsNone(diagnose.opened(self.con))

    def finish(self):
        """việc chẩn đoán giao đã làm xong đúng ngày mở"""
        ref = diagnose.opened(self.con)['viec']
        self.con.execute("UPDATE actions SET status='DONE', closed_at=? WHERE key=?", (f'{self.day}T02:00:00+00:00', ref))

    def old(self, sql_time): self.con.execute("UPDATE actions SET closed_at=? WHERE key LIKE 'k%'", (sql_time,))

    def test_unfinished_task_is_not_scored(self):
        self.closed(3, 'DONE'); self.closed(3, 'STUCK'); self.go(self.day)
        later = self.day + dt.timedelta(days=diagnose.DAYS)
        self.assertIn('việc chưa làm xong', self.go(later).read_text('utf-8'))
        for i in (1, 2): text = self.go(later + dt.timedelta(days=diagnose.DAYS*i)).read_text('utf-8')
        self.assertIn('CHƯA LÀM ĐƯỢC', text)

    def test_after_uses_only_new_data(self):
        self.closed(3, 'DONE'); self.closed(3, 'STUCK'); self.go(self.day); self.finish()
        self.old(f'{self.day - dt.timedelta(days=1)}T00:00:00+00:00')             # số trước khi làm xong không được tính lại
        text = self.go(self.day + dt.timedelta(days=diagnose.DAYS)).read_text('utf-8')
        self.assertIn('mới có 1/5 mẫu', text)

    def test_worse_result_is_recorded_and_cools_down(self):
        self.closed(3, 'DONE'); self.closed(3, 'STUCK'); self.go(self.day); self.finish()
        self.con.execute("UPDATE actions SET status='STUCK', closed_at=? WHERE key LIKE 'k%'", (f'{self.day}T03:00:00+00:00',))
        text = self.go(self.day + dt.timedelta(days=diagnose.DAYS)).read_text('utf-8')
        self.assertIn('KÉM HƠN', text); self.assertIsNone(diagnose.opened(self.con))
        self.assertIn('stuck', diagnose.cooling(self.con, dt.date.today()))
        self.assertTrue([a for a in actions.open_list(self.con) if a['key'].startswith('meeting:diagnose-undo:')])
        self.assertEqual([r[0] for r in self.con.execute('SELECT grp FROM memory_notes')], ['failed'])

    def test_audience_numbers_only_count_newer_episodes(self):
        pub = self.root/'series'/'s'/'publish'; pub.mkdir(parents=True)
        curve = [[i/10, .5, .5] for i in range(10)]
        (pub/'retention.json').write_text(json.dumps({'ep05-s1': curve, 'ep12-s1': curve}), 'utf-8')
        real = diagnose._published
        diagnose._published = lambda con: {('ep05', 1): '2026-03-05', ('ep12', 1): '2026-03-06'}
        try: self.assertEqual((diagnose.retention_end(self.con, self.root, self.work, '2026-03-01')[1], diagnose.retention_end(self.con, self.root, self.work, '2026-03-01', 9)[1]), (2, 1))
        finally: diagnose._published = real

if __name__ == '__main__': unittest.main()
