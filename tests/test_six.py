"""sáu chỗ hở: tập không đạt có người sửa, việc nội dung có người làm và nghiệm thu, báo cáo trước họp,
mục tiêu bản full, kết luận thử nghiệm vào bộ nhớ"""
import pathlib, tempfile, unittest
from core import analytics, content, db, followup, meetings, memory, preview, teamreport
from tests.test_orchestrator import Flow as Base

PIPE_PREVIEW = {'script': 'S_MUA_2/TAP_{n:02d}*.md', 'built': 'episodes/{ep}/done.txt', 'build': 'b.py', 'review': 'r.py',
                'package': 'p.py', 'preview': 'v.py', 'preview_inputs': ['series/s/episodes/{ep}/*.txt']}


def fresh(case):
    tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); case.addCleanup(tmp.cleanup)
    con = db.connect(pathlib.Path(tmp.name)/'x.db'); case.addCleanup(con.close)
    return pathlib.Path(tmp.name), con


class Broken(Base):
    def fixes(self): return self.con.execute("SELECT key, title, owner, status FROM actions WHERE key LIKE 'meeting:fix:%'").fetchall()

    def test_failed_full_video_gets_an_owner_and_is_not_rerendered(self):
        self.produce(); self.tick(); self.take('cpu', self.check(0)); self.tick(); self.tick()
        rows = self.fixes(); self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['owner'], 'engineer'); self.assertIn('KHÔNG dựng/render lại ep01', rows[0]['title']); self.assertIn('đen hình', rows[0]['title'])
        self.assertEqual(followup.pick(self.con)['key'], rows[0]['key'])
        self.assertEqual(self.con.execute("SELECT severity FROM incidents WHERE subsystem='episode'").fetchone()[0], 2)

    def test_failed_episode_meets_at_once_without_a_second_job(self):
        self.produce(); self.tick(); self.take('cpu', self.check(0)); self.tick()
        with db.tx(self.con): db.audit(self.con, 'ceo', 'meeting.reason', 'khác', reason='vừa họp xong')
        self.assertIsNotNone(meetings.step(self.con, self.root/'mp', root=self.root))
        self.assertEqual(self.con.execute("SELECT count(*) FROM actions WHERE key LIKE 'meeting:incident:%'").fetchone()[0], 0)

    def test_failed_preview_is_repaired_then_closed(self):
        (self.sd/'series.json').write_text(__import__('json').dumps({'name': 'S', 'pipeline': PIPE_PREVIEW}), 'utf-8')
        d = self.sd/'episodes'/'ep01'; d.mkdir(parents=True); (d/'done.txt').write_text('1')
        def seen(ok):
            preview.record(self.con, 's:ep01', preview.stamp(self.root, PIPE_PREVIEW['preview_inputs'], 'ep01'), ok, 8 if ok else 5, [] if ok else [{'khung': 'k1', 'mo_ta': 'che mặt'}], 'm')
        self.tick(); seen(False); self.tick()
        rows = self.fixes(); self.assertIn('che mặt', rows[0]['title']); self.assertIn('episodes/ep01', rows[0]['title'])
        for n in range(2, 6):                                  # sửa mãi không đạt: thôi giao thêm sau 3 lần
            (d/'done.txt').write_text(str(n)); seen(False); self.tick()
        self.assertEqual(len(self.fixes()), 3)
        (d/'done.txt').write_text('ok'); seen(True); self.tick()
        self.assertEqual({r['status'] for r in self.fixes()}, {'DONE'})


del Base


class Content(unittest.TestCase):
    def setUp(self): _, self.con = fresh(self)

    def test_only_content_roles_and_no_duplicates_or_overload(self):
        self.assertIsNone(content.add(self.con, 's', 'phantich', 'đọc số'))
        self.assertTrue(content.add(self.con, 's', 'bienkich', 'mở tập bằng câu hỏi gây tò mò'))
        self.assertIsNone(content.add(self.con, 's', 'bienkich', 'Mở tập bằng câu hỏi gây tò mò'))
        content.add(self.con, 's', 'bienkich', 'cảnh cuối treo lửng'); content.add(self.con, 's', 'bienkich', 'bớt thoại cảnh hai xuống nửa')
        self.assertIsNone(content.add(self.con, 's', 'bienkich', 'thêm một trò đùa về lương'))
        self.assertIsNone(followup.pick(self.con))              # khâu viết làm, không đưa cho Sếp / người sửa mã

    def test_done_needs_a_real_quote_and_two_misses_block(self):
        content.add(self.con, 's', 'bienkich', 'mở tập bằng câu hỏi'); script = 'Lê Minh: Ai lấy mất hợp đồng của tôi?'
        tasks = content.pending(self.con, 's', 'writer')
        fake = {'viec': [{'so': 1, 'dat': True, 'trich': 'câu này không hề có trong bản viết'}]}
        self.assertEqual(content.settle(self.con, tasks, fake, quote_in=script)[0][1], False)
        self.assertEqual(len(content.pending(self.con, 's', 'writer')), 1)
        content.settle(self.con, tasks, fake, quote_in=script)
        self.assertEqual(self.con.execute('SELECT status FROM actions').fetchone()[0], 'BLOCKED')

    def test_done_with_quote_closes(self):
        content.add(self.con, 's', 'bienkich', 'mở tập bằng câu hỏi'); tasks = content.pending(self.con, 's', 'writer')
        content.settle(self.con, tasks, {'viec': [{'so': 1, 'dat': True, 'trich': 'Ai lấy mất  hợp đồng'}]}, quote_in='Ai lấy mất hợp đồng của tôi?')
        self.assertEqual(self.con.execute('SELECT status FROM actions').fetchone()[0], 'DONE')


class Audience(unittest.TestCase):
    def setUp(self): self.root, self.con = fresh(self)

    def test_goal_needs_three_videos_then_reports_missed(self):
        self.assertIsNone(teamreport.full_goal(self.con, 's')['got'])
        for n, v in enumerate((8, 18, 30), 1):
            self.assertFalse(teamreport.full_goal(self.con, 's')['missed'])
            analytics.put(self.con, 'youtube', f's:ep0{n}-full', '2026-01-01', 'x', v)
        analytics.put(self.con, 'youtube', 't:ep01-full', '2026-01-01', 'x', 9999)        # series khác không lẫn vào
        g = teamreport.full_goal(self.con, 's'); self.assertEqual((g['got'], g['target'], g['missed']), (18, 50, True))
        self.assertIn('CHƯA ĐẠT', teamreport.goal_line(self.con, 's'))

    def test_every_role_submits_a_report(self):
        (self.root/'series'/'s'/'publish').mkdir(parents=True)
        r = teamreport.build(self.con, self.root, 's')
        self.assertEqual(set(r), {'kho', 'bienkich', 'sanxuat', 'duyet', 'dangbai', 'phantich', 'thietke', 'nghiencuu'})
        self.assertTrue(all(r.values()))


class Conclusions(unittest.TestCase):
    def test_experiment_result_reaches_the_writer(self):
        _, con = fresh(self)
        analytics.add_experiment(con, 'mở đầu bằng cảnh gay cấn', 'youtube', ['a'], ['b'], min_sample=1, age_days=0)
        analytics.put(con, 'youtube', 'a', '2026-01-01', 'x', 100); analytics.put(con, 'youtube', 'b', '2026-01-01', 'x', 200)
        analytics.evaluate(con)
        self.assertIn('NÊN GIỮ', memory.brief(con)); self.assertIn('mở đầu bằng cảnh gay cấn', memory.brief(con))


class Designer(unittest.TestCase):
    def test_task_changes_only_hook_and_expression(self):
        import importlib, sys
        tools = pathlib.Path(__file__).resolve().parents[1]/'series'/'tay_du_ky'/'tools'
        sys.path[:0] = [str(tools), str(tools.parents[2]/'engine')]
        art = importlib.import_module('thumb_art')
        sp = dict(bg='x', hook='CŨ', chars=[('tang', .2, 1, 'shock', 0), ('bajie', .7, 1, 'joy', 0)])
        got = art.adjust(sp, {'hook': 'ai lấy tiền?', 'bieu_cam': ['rage', 'không có']})
        self.assertEqual((got['hook'], got['bg'], [c[3] for c in got['chars']]), ('AI LẤY TIỀN?', 'x', ['rage', 'joy']))
        self.assertEqual(art.adjust(sp, {'hook': 'x'*40})['hook'], 'CŨ')
