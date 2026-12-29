import datetime as dt, json, pathlib, tempfile, unittest
from core import db, importer
from core.publishing import verify

NOW = dt.datetime(2026, 12, 30, 12, 0, tzinfo=dt.timezone.utc)


def yt(privacy='private', at=None, upload='processed'):
    return {'id': 'v', 'status': {'privacyStatus': privacy, 'uploadStatus': upload, **({'publishAt': at} if at else {})}}


class Judge(unittest.TestCase):
    def test_youtube(self):
        g = dt.timedelta(hours=6); j = lambda v: verify.judge_youtube(v, NOW, g)[0]
        self.assertEqual(j(yt('public')), 'PUBLISHED')
        self.assertEqual(j(yt(at='2026-12-31T05:00:00Z')), 'SCHEDULED')
        self.assertEqual(j(yt(at='2026-12-30T11:00:00Z')), 'SCHEDULED')          # trễ trong hạn cho phép
        self.assertEqual(j(yt(at='2026-12-29T05:00:00Z')), 'UNKNOWN')
        self.assertEqual(j(yt()), 'UNKNOWN')                                    # riêng tư, không hẹn: sẽ không bao giờ lên
        self.assertEqual(j(yt(upload='rejected')), 'FAILED')
        self.assertEqual(j(None), 'UNKNOWN')

    def test_buffer(self):
        g = dt.timedelta(hours=6); j = lambda **p: verify.judge_buffer(p or None, NOW, g)[0]
        self.assertEqual(j(status='sent', externalLink='u'), 'PUBLISHED')
        self.assertEqual(j(status='scheduled', dueAt='2026-12-31T05:00:00.000Z'), 'SCHEDULED')
        self.assertEqual(j(status='scheduled', dueAt='2026-12-29T05:00:00.000Z'), 'UNKNOWN')
        self.assertEqual(j(status='error', error={'message': 'x'}), 'FAILED')
        self.assertEqual(j(status='needs_approval'), 'UNKNOWN')
        self.assertEqual(j(), 'UNKNOWN')


class Run(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = pathlib.Path(self.tmp.name)
        self.sd = self.root/'series'/'s'; (self.sd/'publish').mkdir(parents=True)
        (self.sd/'series.json').write_text('{}', 'utf-8')
        self.book({'youtube': {'state': 'uploaded', 'id': 'y1'}, 'tiktok': {'state': 'queued', 'id': 't1'}})
        self.con = db.connect(self.root/'c.db'); importer.run(self.con, self.root)

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def book(self, row):
        (self.sd/'publish'/'state.json').write_text(json.dumps({'ep01-full': row, 'days': {'ep01': '2026-12-29'}}), 'utf-8')

    def row(self, platform):
        return self.con.execute('SELECT * FROM publish_jobs WHERE platform=?', (platform,)).fetchone()

    def open_incidents(self):
        return [r[0] for r in self.con.execute('SELECT resource FROM incidents WHERE resolved_at IS NULL')]

    def run_with(self, youtube=None, tiktok=None):
        data = {'youtube': youtube if youtube is not None else {'y1': yt('public')},
                'tiktok': tiktok if tiktok is not None else {'t1': {'status': 'sent', 'externalLink': 'u'}}}
        def fetch(platform, ids):
            if isinstance(data[platform], Exception): raise data[platform]
            return data[platform]
        return verify.run(self.con, fetch, NOW)

    def test_published_survives_reimport(self):
        self.assertEqual(self.run_with()['PUBLISHED'], 2)
        importer.run(self.con, self.root)
        self.assertEqual((self.row('youtube')['status'], self.row('youtube')['url']), ('PUBLISHED', 'https://youtu.be/v'))
        self.assertEqual(self.open_incidents(), [])

    def test_failed_opens_incident_and_recovers(self):
        self.run_with(tiktok={'t1': {'status': 'error', 'error': {'message': 'hỏng'}}})
        importer.run(self.con, self.root)
        self.assertEqual(self.row('tiktok')['status'], 'FAILED'); self.assertEqual(self.open_incidents(), ['s:ep01:0:tiktok'])
        self.run_with()
        self.assertEqual(self.row('tiktok')['status'], 'PUBLISHED'); self.assertEqual(self.open_incidents(), [])

    def test_unreachable_changes_nothing(self):
        r = self.run_with(youtube=ConnectionError())
        self.assertEqual(r['unreachable'], ['youtube: ConnectionError'])
        self.assertEqual((self.row('youtube')['status'], self.row('youtube')['verified_at']), ('SCHEDULED', None))

    def test_new_post_id_in_book_resets_verification(self):
        self.run_with(tiktok={})
        self.book({'youtube': {'state': 'uploaded', 'id': 'y1'}, 'tiktok': {'state': 'queued', 'id': 't2'}})
        importer.run(self.con, self.root)
        self.assertEqual((self.row('tiktok')['status'], self.row('tiktok')['verified_at']), ('SCHEDULED', None))


if __name__ == '__main__':
    unittest.main()
