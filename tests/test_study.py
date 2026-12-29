import json, pathlib, tempfile, unittest
from core import actions, db, study

ANSWER = json.dumps({'bai_hoc': [{'nhom': 'mo_dau', 'quan_sat': 'a', 'cach_lam': 'b'}, {'nhom': 'lạ', 'quan_sat': 'x'}], 'diem_cua_ta': 7,
                     'ta_kem': [{'mo_ta': 'phụ đề che mặt', 'sua': 'hạ phụ đề', 'muc': 2}, {'mo_ta': 'mở đầu chậm', 'sua': 'đẩy máy', 'muc': 1}]})
VIDEOS = [dict(id='a', title='A', views=200_000), dict(id='b', title='B', views=2_000_000), dict(id='c', title='C', views=150_000), dict(id='d', title='D', views=50)]


class Study(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name); self.folder = self.root/'nc'
        d = self.root/'docs'/'nghien_cuu'; d.mkdir(parents=True)
        (d/'kenh_tham_khao.json').write_text(json.dumps([{'ten': 'K', 'url': 'https://www.youtube.com/@k'}]), 'utf-8')
        self.con = db.connect(self.root/'t.db')

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def run_once(self):
        def watch(video, tmp): (tmp/'mau.jpg').write_bytes(b'j')
        return study.run(self.con, self.folder, self.root, ask=lambda p, cwd: ANSWER, scan=lambda u: VIDEOS, watch=watch, ours=lambda r, t: 's')

    def test_learns_the_outlier_once_and_gives_one_job(self):
        first = self.run_once()
        self.assertEqual((first['video']['id'], len(first['bai_hoc']), first['ta_kem'][0]['muc']), ('b', 1, 1))
        self.assertEqual([self.run_once()['video']['id'], self.run_once()['video']['id']], ['a', 'c'])
        self.assertIsNone(self.run_once())                                    # dưới mức học thì không học
        jobs = [a for a in actions.open_list(self.con) if a['key'].startswith('study:')]
        self.assertEqual(len(jobs), 1); self.assertIn('mở đầu chậm', jobs[0]['title']); self.assertIn('series/s/', jobs[0]['title'])

    def test_bad_answer_is_not_recorded_as_studied(self):
        with self.assertRaises(ValueError):
            study.run(self.con, self.folder, self.root, ask=lambda p, cwd: 'xin lỗi', scan=lambda u: VIDEOS, watch=lambda v, t: (t/'mau.jpg').write_bytes(b'j'), ours=lambda r, t: None)
        self.assertFalse((self.folder/'so.json').exists())

    def test_discovery_keeps_only_real_strong_channels(self):
        found = json.dumps([{'ten': 'mạnh', 'url': 'https://www.youtube.com/@big'}, {'ten': 'yếu', 'url': 'https://www.youtube.com/@small'},
                            {'ten': 'giả', 'url': 'file:///etc'}, {'ten': 'cũ', 'url': 'https://www.youtube.com/@k'}])
        scan = lambda u: VIDEOS[:3] if u.endswith('@big') else VIDEOS[3:]
        self.assertEqual(study.discover(self.con, self.folder, self.root, search=lambda p: found, scan=scan), 1)
        self.assertEqual([x['ten'] for x in study.sources(self.root, self.folder)], ['K', 'mạnh'])

    def test_scan_reads_short_videos_of_a_handle(self):
        def get(path):
            if path.startswith('channels'): self.assertIn('forHandle=%40k', path); return {'items': [{'contentDetails': {'relatedPlaylists': {'uploads': 'U'}}}]}
            if path.startswith('playlistItems'): return {'items': [{'contentDetails': {'videoId': i}} for i in ('a', 'b')]}
            v = lambda i, d: {'id': i, 'snippet': {'title': i}, 'statistics': {'viewCount': '5'}, 'contentDetails': {'duration': d}}
            return {'items': [v('a', 'PT59S'), v('b', 'PT12M')]}
        self.assertEqual(study.scan('https://www.youtube.com/@k', get), [{'id': 'a', 'title': 'a', 'views': 5}])

    def test_owner_main_channel_first_and_no_trailers(self):
        f = self.root/'docs'/'nghien_cuu'/'kenh_tham_khao.json'
        f.write_text(json.dumps([{'ten': 'K', 'url': 'u1'}, {'ten': 'M', 'url': 'u2', 'chinh': True}]), 'utf-8')
        lists = {'u1': [dict(id='x', title='x', views=9_000_000), dict(id='y', title='y', views=1000)],
                 'u2': [dict(id='t', title='OFFICIAL TRAILER', views=9_000_000), dict(id='m', title='Why', views=200_000)]}
        self.assertEqual(study.pick(self.root, self.folder, {}, lists.get)['id'], 'm')

    def test_broken_download_moves_on(self):
        def watch(video, tmp):
            if video['id'] == 'b': raise RuntimeError('403')
            (tmp/'mau.jpg').write_bytes(b'j')
        out = study.run(self.con, self.folder, self.root, ask=lambda p, cwd: ANSWER, scan=lambda u: VIDEOS, watch=watch, ours=lambda r, t: None)
        self.assertEqual(out['video']['id'], 'a')

    def test_subtitles_become_plain_text(self):
        self.assertEqual(study.words('WEBVTT\n\n00:00.000 --> 00:01.000\nxin <c>chào</c>\n\n00:01.000 --> 00:02.000\nxin chào\nbạn'), 'xin chào bạn')


if __name__ == '__main__': unittest.main()
