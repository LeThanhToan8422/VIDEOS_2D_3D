"""`core.cli run` (không --only) chỉ được một bản cho mỗi database; bản chết đột ngột không được để lại khoá."""
import os, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
# Chạy cli thật nhưng thay mọi việc của vòng điều phối: bản đầy đủ in READY rồi đứng yên, không đụng gì bên ngoài.
STUB = """
import sys, time
from core import cli
sys.stdout.reconfigure(encoding='utf-8')
cli.routines.run = lambda con: (print('READY', flush=True), time.sleep(120))
cli.orchestrator.handlers = lambda path: {}
cli.orchestrator.tick = lambda con, only=None: []
cli.orchestrator.live = lambda con, only: False
cli.orchestrator.plan = lambda con: []
cli.worker.run_one = lambda *a: None
sys.exit(cli.main(sys.argv[1:]))
"""


class SingleInstance(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.env = {**os.environ, 'CHILL_DB': str(pathlib.Path(tmp.name)/'chill.db'), 'PYTHONIOENCODING': 'utf-8'}

    def cmd(self, *args): return [sys.executable, '-c', STUB, 'run', *args]

    def start(self):
        p = subprocess.Popen(self.cmd(), cwd=ROOT, env=self.env, stdout=subprocess.PIPE, encoding='utf-8')
        self.addCleanup(p.communicate); self.addCleanup(p.kill)        # chạy ngược thứ tự: kill trước
        self.assertEqual(p.stdout.readline().strip(), 'READY')
        return p

    def run_once(self, *args):
        return subprocess.run(self.cmd(*args), cwd=ROOT, env=self.env, capture_output=True, encoding='utf-8', timeout=60)

    def test_second_run_exits_and_lock_dies_with_process(self):
        first = self.start()
        second = self.run_once()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn('đã có một bản', second.stdout)
        self.assertNotIn('READY', second.stdout)
        only = self.run_once('--only', 'tay_du_ky:ep10')                 # chế độ một tập không bị chặn
        self.assertEqual(only.returncode, 0, only.stderr)
        self.assertIn('dừng:', only.stdout)
        first.kill(); first.wait()                                       # chết đột ngột, không kịp dọn gì
        self.start()


if __name__ == '__main__':
    unittest.main()
