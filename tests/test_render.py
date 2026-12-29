import json, os, pathlib, sys, tempfile, unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'engine'), str(ROOT/'studio')]
import renderq, render_queue
from core import db, pipeline, queue, render

# lệnh render giả: ghi nhật ký thứ tự, tạo video full; tập có file <ep>.hong thì thoát lỗi
FAKE = '''import sys, pathlib
sd = pathlib.Path(__file__).resolve().parents[1]; ep = sys.argv[1]
with open(sd/'order.txt', 'a') as f: f.write(ep + '\\n')
if (sd/f'{ep}.hong').exists(): sys.exit(1)
(sd/'output').mkdir(exist_ok=True); (sd/'output'/f'{ep}_FULL.mp4').write_bytes(b'x')
'''


class RenderQueue(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); d = pathlib.Path(self.tmp.name)
        self.work = d/'work'; self.work.mkdir(); self.series = d/'series'
        for sid in ('chinh', 'demo'):
            (self.series/sid/'tools').mkdir(parents=True); (self.series/sid/'tools'/'r.py').write_text(FAKE, 'utf-8')
            (self.series/sid/'series.json').write_text('{"render": "tools/r.py"}', 'utf-8')
        (self.series/'kenh.json').write_text('{"default_series": "chinh"}', 'utf-8')
        self.posted = set()
        self.patches = [mock.patch.object(renderq, 'W', self.work), mock.patch.object(renderq, 'ALL', self.series), mock.patch.object(renderq, 'DEFAULT', 'chinh'),
                        mock.patch.object(renderq, '_posted', lambda sid: {e for s, e in self.posted if s == sid}), mock.patch.dict(os.environ, {'CHILL_DB': ''})]
        self.patches.append(mock.patch.object(pipeline, 'handle_qa', lambda *a, **k: (lambda payload, task: None)))
        for p in self.patches: p.start()
        self.runner = render.Runner(d, self.work, lambda sid, ep: (sid, ep) in self.posted)

    def tearDown(self):
        for p in self.patches: p.stop()
        self.tmp.cleanup()

    def step(self): return render_queue.step(self.runner, f'render:{os.getpid()}', log=lambda *a, **k: None)

    def order(self, sid='chinh'): return (self.series/sid/'order.txt').read_text().split()

    def test_order_top_and_two_series(self):
        for e in ('ep10', 'ep11', 'demo:ep01'): renderq.add(e)
        renderq.add('ep12', top=True)
        self.assertEqual(renderq.pending(), ['ep12', 'ep10', 'ep11', 'demo:ep01'])
        self.assertEqual([self.step() for _ in range(5)], [('ep12', True), ('ep10', True), ('ep11', True), ('demo:ep01', True), None])
        self.assertEqual((self.order(), self.order('demo'), renderq.pending()), (['ep12', 'ep10', 'ep11'], ['ep01'], []))

    def test_three_failures_then_listed_as_failed_and_can_be_readded(self):
        (self.series/'chinh'/'ep10.hong').write_text(''); renderq.add('ep10')
        with mock.patch.object(queue, 'backoff', lambda n: 0):
            self.assertEqual([self.step() for _ in range(4)], [('ep10', False)]*3 + [None])
        self.assertEqual((renderq.failed(), renderq.pending()), (['ep10'], []))
        (self.series/'chinh'/'ep10.hong').unlink(); renderq.add('ep10')
        self.assertEqual((self.step(), renderq.failed()), (('ep10', True), []))

    def test_crash_resumes_without_using_an_attempt(self):
        renderq.add('ep10')
        with renderq.session() as con:
            queue.claim(con, 'render:999999999', ['render'])                  # tiến trình đã chết
        self.assertEqual(renderq.current(), '')
        self.assertEqual(self.step(), ('ep10', True))
        with renderq.session() as con: self.assertEqual(render.find(con, 'chinh', 'ep10')['attempts'], 1)

    def test_running_job_is_current_and_cannot_be_removed(self):
        renderq.add('ep10'); renderq.add('ep11')
        with renderq.session() as con: queue.claim(con, f'render:{os.getpid()}', ['render'])
        self.assertEqual(renderq.current(), 'ep10'); self.assertFalse(renderq.remove('ep10'))
        self.assertTrue(renderq.remove('ep11')); self.assertEqual(renderq.pending(), ['ep10'])

    def test_render_queues_a_technical_check(self):
        renderq.add('ep10'); self.step()
        with renderq.session() as con: self.assertEqual(con.execute("SELECT count(*) FROM tasks WHERE type='qa' AND status='QUEUED'").fetchone()[0], 1)

    def test_published_is_never_rendered(self):
        renderq.add('ep10'); self.posted.add(('chinh', 'ep10'))
        self.assertEqual((renderq.pending(), self.step()), ([], None))
        self.assertFalse((self.series/'chinh'/'order.txt').exists())

    def test_finished_episode_is_not_rendered_again(self):
        out = self.series/'chinh'/'output'; out.mkdir(); (out/'ep10_FULL.mp4').write_bytes(b'x')
        (self.work/'run_ep10.status.txt').write_text('10:00:00 KET THUC - khong loi\n'); renderq.add('ep10')
        self.assertEqual(self.step(), ('ep10', True)); self.assertFalse((self.series/'chinh'/'order.txt').exists())


if __name__ == '__main__': unittest.main()
