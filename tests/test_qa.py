import pathlib, shutil, subprocess, tempfile, unittest
from core import assets, config, db, importer, qa, state

LIMITS = config.SPEC['qa.limits'][0]
# giới hạn thu nhỏ để tạo video thử trong vài giây
SMALL = {**LIMITS, 'long': {'size': [320, 180], 'seconds': [2, 60]}}


def make(path, video='testsrc2=s=320x180:r=24', audio='sine=f=440', seconds=12, extra=()):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'{video}:d={seconds}', '-f', 'lavfi', '-i', f'{audio}:d={seconds}', *extra,
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', str(path)], check=True)
    return path


@unittest.skipUnless(shutil.which('ffmpeg'), 'cần ffmpeg')
class Gates(unittest.TestCase):
    """video thật do ffmpeg tạo, đo thật"""
    def setUp(self): self.tmp = tempfile.TemporaryDirectory(); self.d = pathlib.Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def bad(self, f): return ' | '.join(qa.judge(qa.measure(f), 'long', SMALL)[0])

    def test_good_video_passes(self): self.assertEqual(self.bad(make(self.d/'a.mp4')), '')

    def test_black_in_the_middle_blocks(self):
        f = make(self.d/'b.mp4', extra=('-vf', "drawbox=c=black:t=fill:enable='between(t,4,8)'"))
        self.assertIn('đen hình', self.bad(f))

    def test_silence_and_missing_audio_block(self):
        self.assertIn('im lặng', self.bad(make(self.d/'c.mp4', extra=('-af', "volume=0:enable='between(t,2,11)'"))))
        f = self.d/'d.mp4'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(make(self.d/'a.mp4')), '-an', '-c:v', 'copy', str(f)], check=True)
        self.assertIn('không có tiếng', self.bad(f))

    def test_wrong_shape_and_damaged_file_block(self):
        self.assertIn('khung', self.bad(make(self.d/'e.mp4', video='testsrc2=s=180x320:r=24')))
        f = make(self.d/'g.mp4'); f.write_bytes(f.read_bytes()[:f.stat().st_size//2])
        self.assertIn('hỏng', self.bad(f))


class Records(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name)
        self.con = db.connect(self.root/'t.db'); (self.root/'series'/'s'/'output').mkdir(parents=True)
        self.con.execute("INSERT INTO series VALUES('s','S','ACTIVE','t','t')")
        self.con.execute("INSERT INTO episodes(episode_id, series_id, number, status, created_at, updated_at) VALUES('s:ep01','s',1,'QUALITY_REVIEW','t','t')")
        self.f = self.root/'series'/'s'/'output'/'ep01_FULL.mp4'; self.f.write_bytes(b'video')
        self.con.execute("INSERT INTO assets(asset_id, episode_id, type, storage_uri, size, local, created_at) VALUES('a','s:ep01','full','series/s/output/ep01_FULL.mp4',5,1,'t')")

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def test_failed_technical_gate_blocks_approval_even_with_high_score(self):
        score = lambda: self.con.execute('INSERT INTO qa_reports VALUES(?,?,1,9.5,?,?,NULL,?)', (db.new_id(), 's:ep01', '{}', 'ceo', db.now()))
        broken = {'broken': 'x'}
        self.assertFalse(qa.episode(self.con, 's:ep01', self.root, lambda f: broken, log=lambda *a, **k: None)[0]); score()
        with self.assertRaises(state.Rejected): state.episode(self.con, 's:ep01', 'APPROVED', 'ceo', 'x')

    def test_release_comparison(self):
        name = 's__output__ep01_FULL.mp4'; sha = importer.sha256(self.f)
        kind = lambda remote: [k for k, v in assets.verify(self.con, remote, self.root).items() if v]
        self.assertEqual(kind({name: (5, sha)}), ['khop'])
        self.assertEqual(kind({name: (5, '0'*64)}), ['lech'])
        self.assertEqual(self.con.execute('SELECT count(*) FROM incidents WHERE resolved_at IS NULL').fetchone()[0], 1)
        self.assertEqual(kind({}), ['chi_tren_may']); self.f.unlink()
        self.assertEqual(kind({name: (5, sha)}), ['chi_tren_release']); self.assertEqual(kind({}), ['mat'])
        pub = self.root/'series'/'s'/'publish'; pub.mkdir(); (pub/'removed.json').write_text('{"output/ep01_FULL.mp4": "chủ kênh cho xoá"}', 'utf-8')
        self.assertEqual(kind({}), ['da_xoa'])                              # xoá có chủ ý: đóng cảnh báo
        self.assertEqual(self.con.execute('SELECT count(*) FROM incidents WHERE resolved_at IS NULL').fetchone()[0], 0)


if __name__ == '__main__': unittest.main()
