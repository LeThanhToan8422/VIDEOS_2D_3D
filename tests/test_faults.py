"""đặc tả §39.4: ổ gần đầy thì watchdog mở sự cố, có chỗ lại thì tự đóng"""
import unittest, pathlib, tempfile, collections
from unittest import mock
from core import db, watchdog

Usage = collections.namedtuple('Usage', 'total used free')


class DiskNearFull(unittest.TestCase):
    def test_incident_opens_and_closes(self):
        with tempfile.TemporaryDirectory() as d:
            con = db.connect(pathlib.Path(d)/'t.db')
            def run(free):
                with mock.patch('core.health.shutil.disk_usage', return_value=Usage(1e12, 0, free)): watchdog.once(con, pathlib.Path(d))
                return con.execute("SELECT count(*) FROM incidents WHERE resource='disk' AND resolved_at IS NULL").fetchone()[0]
            try:
                self.assertEqual(run(1e8), 1)
                self.assertEqual(run(1e8), 1)          # không mở trùng
                self.assertEqual(run(9e11), 0)
            finally:
                con.close()


if __name__ == '__main__':
    unittest.main()
