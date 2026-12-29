"""đặc tả §40.D: số nền tảng không trả về thì để trống, không ghi 0"""
import unittest, pathlib, tempfile
from unittest import mock
from core.publishing import buffer


class FakeSeries:
    name = id = 'demo'
    def __init__(self, pub): self.pub, self.saved = pathlib.Path(pub), None
    def state(self): return {'ep01-full': {'tiktok': {'state': 'queued', 'id': 'p1', 'dueAt': '2026-01-01T05:00:00.000Z'}}}
    def save(self, name, data): self.saved = data


def check(metrics):
    with tempfile.TemporaryDirectory() as d:
        se = FakeSeries(d)
        with mock.patch.object(buffer, 'gql', return_value={'a0': {'status': 'sent', 'metrics': metrics}}): buffer.check(se)
        return se.saved['ep01-full']['tiktok']


class Missing(unittest.TestCase):
    def test_no_metrics_is_empty_not_zero(self):
        m = check([])
        self.assertEqual((m['views'], m['reach'], m['reactions']), (None, None, None))

    def test_real_zero_stays_zero(self):
        self.assertEqual(check([{'type': 'views', 'value': 0}])['views'], 0)

    def test_impressions_stand_in_for_views(self):
        self.assertEqual(check([{'type': 'impressions', 'value': 7}])['views'], 7)


if __name__ == '__main__':
    unittest.main()
