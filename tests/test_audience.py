import pathlib, tempfile, unittest
from core import analytics, bench, community, db, optimize


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name); self.con = db.connect(self.root/'c.db')

    def tearDown(self): self.con.close(); self.tmp.cleanup()


class Audience(Base):
    def test_classify(self):
        for text, kind in (('Hay quá 😂', 'praise'), ('Khi nào ra tập tiếp vậy', 'request'), ('Con mèo đâu rồi?', 'question'), ('nhỏ tiếng quá', 'complaint'), ('ok', 'other')):
            self.assertEqual(community.classify(text), kind, text)

    def test_ingest_once_and_missing_permission(self):
        got = lambda: [dict(comment_id='c', video='v', at='2999-01-01T00:00:00Z', text='hóng tập tiếp', likes=2)]
        self.assertEqual(community.ingest(self.con, got, lambda: {'v': 's:ep01-s1'}), 1); self.assertEqual(community.ingest(self.con, got, dict), 0)
        self.assertEqual(community.summary(self.con)['counts'], {'request': 1})
        def denied(): raise community.NoScope('cần đăng nhập lại')
        self.assertIsNone(community.ingest(self.con, denied)); self.assertEqual(self.con.execute('SELECT count(*) FROM incidents WHERE resolved_at IS NULL').fetchone()[0], 1)

    def test_retention(self):
        pub = self.root/'series'/'s'/'publish'; pub.mkdir(parents=True); (pub.parent/'series.json').write_text('{}', 'utf-8')
        self.assertIn('chưa có', analytics.retention(self.con, self.root)[0])
        (pub/'retention.json').write_text(str({'a': [[i/20, 1 - i/40] for i in range(20)]}).replace("'", '"'), 'utf-8')
        self.assertIn('còn 95%', analytics.retention(self.con, self.root)[0])


class Improve(Base):
    CASES = [('a', 1, True), ('b', 0, False)]

    def test_worse_is_flagged_and_not_the_new_baseline(self):
        self.assertEqual(bench.run(self.con, 'qa', 'v1', self.CASES, bool)['verdict'], 'BASELINE')
        self.assertEqual(bench.run(self.con, 'qa', 'v2', self.CASES, lambda x: True)['verdict'], 'WORSE')
        def boom(x): raise RuntimeError('x')
        r = bench.run(self.con, 'qa', 'v3', self.CASES, boom); self.assertEqual((r['errors'], r['verdict'], r['baseline']), (2, 'WORSE', 1.0))

    def test_render_hours(self):
        (self.root/'run_s_ep01.log').write_text('== BAT DAU 2026-01-01T23:00:00 ==\nTIEN_DO 5 x\n== XONG 2026-01-02T01:30:00 ==\n', 'utf-8')
        (self.root/'run_s_ep02.log').write_text('== BAT DAU 2026-01-01T09:00:00 ==\n', 'utf-8')
        self.assertEqual(optimize.render_hours(self.root), {'s_ep01': 2.5})


if __name__ == '__main__':
    unittest.main()
