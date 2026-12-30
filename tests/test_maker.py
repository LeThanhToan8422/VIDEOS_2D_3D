import json, pathlib, tempfile, unittest
from unittest import mock
from core import chat, config, db, maker, queue


class Maker(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)/'du_an'; (self.root/'series'/'thu').mkdir(parents=True); (self.root/'core').mkdir()
        (self.root/'series'/'thu'/'series.json').write_text('{}', 'utf-8')
        self.db = pathlib.Path(self.tmp.name)/'db'/'chill.db'; self.con = db.connect(self.db); self.addCleanup(self.con.close)
        self.said = []
        note = mock.patch.object(maker.budget, 'note_call'); note.start(); self.addCleanup(note.stop)
        home = mock.patch.object(pathlib.Path, 'home', return_value=pathlib.Path(self.tmp.name)); home.start(); self.addCleanup(home.stop)

    def add(self): return maker.add(self.con, 'thu', 'làm tập 1', self.root)

    def step(self, ask): return maker.step(self.db, self.said.append, ask, self.root)

    def status(self): return [r[0] for r in self.con.execute("SELECT status FROM tasks WHERE type='make'")]

    def writes(self, name, reply):
        def ask(series, prompt, session, note):
            (self.root/name).write_text(str(len(self.said)) + prompt, 'utf-8'); note('đang làm'); return reply, 'phien-1'
        return ask

    def test_viec_xong(self):
        self.add(); self.assertTrue(self.step(self.writes('series/thu/a.txt', 'ok\nTRANG_THAI: XONG file ở a.txt')))
        self.assertEqual(self.status(), ['SUCCEEDED']); self.assertIn('xong: file ở a.txt', self.said)

    def test_con_viec_thi_noi_tiep_cung_phien(self):
        seen = []
        def ask(series, prompt, session, note):
            seen.append(session); (self.root/'series'/'thu'/f'{len(seen)}.txt').write_text('x', 'utf-8')
            return f'TRANG_THAI: {"XONG" if len(seen) == 3 else "CON_VIEC"}', 'phien-1'
        self.add(); self.step(ask)
        self.assertEqual(seen, [None, 'phien-1', 'phien-1']); self.assertEqual(self.status(), ['SUCCEEDED'])

    def test_khong_tien_trien_thi_dung(self):
        calls = []
        self.add(); self.step(lambda *a: (calls.append(1), ('TRANG_THAI: CON_VIEC', 's'))[1])
        self.assertEqual(len(calls), maker.IDLE_ROUNDS); self.assertEqual(self.status(), ['DEAD_LETTER'])

    def test_sua_tep_bao_ve_thi_dung(self):
        self.add(); self.step(self.writes('core/state.py', 'TRANG_THAI: XONG'))
        self.assertEqual(self.status(), ['DEAD_LETTER']); self.assertIn('core/state.py', self.said[-1])

    def test_het_han_muc_thi_cho(self):
        def ask(*a): raise queue.Later(3600, 'hết hạn mức')
        self.add(); self.step(ask)
        self.assertEqual(self.status(), ['QUEUED']); self.assertIsNone(self.step(ask))

    def test_khong_gioi_han_so_phien_nhung_tung_phien_mot(self):
        for _ in range(8): self.add()
        first = queue.claim(self.con, 'a', [maker.LANE]); self.assertTrue(first); self.assertIsNone(queue.claim(self.con, 'b', [maker.LANE]))

    def test_tam_dung_va_dung_lam(self):
        config.set(self.con, 'queue.mode', 'PAUSE', 'owner', 'thử')
        self.assertIn('tạm dừng', self.add()); self.assertIsNone(self.step(self.writes('series/thu/a.txt', '')))
        self.assertIn('đã dừng 1', maker.stop(self.con)); self.assertEqual(self.status(), ['CANCELLED'])

    def test_series_la_va_lenh_chat(self):
        self.assertIn('chưa có series', maker.add(self.con, 'khac', 'x', self.root))
        self.assertIn('đã xếp', chat.perform(self.con, {'lenh': 'lam', 'series': 'thu', 'viec': 'làm tập 1'}, self.root))

    def auto(self, busy=False): return maker.idle(self.con, self.root, lambda con: busy)

    def test_tat_thi_khong_tu_lam_va_may_ban_thi_nhuong(self):
        self.assertIsNone(self.auto())
        maker.auto_on(self.con); self.assertIsNone(self.auto(busy=True)); self.assertEqual(self.status(), [])

    def test_ranh_thi_giao_tap_ke_va_chi_mot_viec(self):
        maker.auto_on(self.con); (self.root/'series'/'thu'/'output').mkdir(); (self.root/'series'/'thu'/'output'/'ep01_FULL.mp4').write_text('v', 'utf-8')
        self.assertIn('thu ep02', self.auto()); self.assertIsNone(self.auto()); self.assertEqual(self.status(), ['QUEUED'])

    def test_bao_xong_ma_khong_co_video_thi_giu_series_lai(self):
        maker.auto_on(self.con); self.auto(); self.step(lambda *a: ('TRANG_THAI: XONG', 's'))
        self.assertEqual(self.status(), ['DEAD_LETTER']); self.assertIsNone(self.auto())
        maker.auto_on(self.con); self.assertIn('thu ep01', self.auto())

    def test_du_hang_cho_dang_thi_nghi(self):
        maker.auto_on(self.con); out = self.root/'series'/'thu'/'output'; out.mkdir()
        for i in range(config.get(self.con, 'backlog.target')): (out/f'ep{i+1:02d}_FULL.mp4').write_text('v', 'utf-8')
        self.assertIsNone(self.auto())

    def test_dung_lam_tat_luon_tu_lam(self):
        maker.auto_on(self.con); self.auto(); maker.stop_all(self.con)
        self.assertFalse(config.get(self.con, 'maker.auto')); self.assertIsNone(self.auto())

    def test_quyen_cua_phien(self):
        with mock.patch.object(chat, 'exe', return_value='claude'): line = maker.command_line('thu', None)
        text = ' '.join(line)
        for bad in ('dangerously', 'bypassPermissions', 'Bash(*)'): self.assertNotIn(bad, text)
        for must in ('Bash(git push:*)', 'Bash(git commit:*)', 'Read(**/secrets/**)', 'Edit(core/**)', 'Edit(series/*/series.json)'): self.assertIn(must, line)


if __name__ == '__main__': unittest.main()
