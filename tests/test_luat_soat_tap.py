"""Luật trong docs/LUAT_SOAT_TAP.md mà máy kiểm được."""
import ast, json, pathlib, re, runpy, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
S2, S3 = ROOT/'series'/'2D_3D', ROOT/'series'/'3D_3D'


def so(p): return int(p.name[2:])


def loi(ep):
    g = runpy.run_path(str(ep/'lines.py'))
    return [l if isinstance(l, str) else l[1] for l in g.get('SCRIPT') or g.get('LINES')]


def hang_so(tep, ten):
    for n in ast.parse(tep.read_text('utf-8')).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == ten: return ast.literal_eval(n.value)
    raise AssertionError(f'thiếu {ten} trong {tep.name}')


class LuatSoatTap(unittest.TestCase):
    def test_ket_co_cau_hoi(self):
        # tập đang hoặc đã dựng; 2D tính từ tập 7 (luật có từ đó)
        for ep in S2.glob('ep*'):
            if so(ep) >= 7 and (ep/'build.py').exists():
                self.assertTrue(any(l.rstrip().endswith('?') for l in loi(ep)[-2:]), f'2D {ep.name}: hai câu cuối không hỏi người xem')
                self.assertRegex((ep/'build.py').read_text('utf-8'), r'\bask\s*=', f'2D {ep.name}: thiếu chữ hỏi ở cuối (ask)')
        for ep in S3.glob('ep*'):
            if so(ep) >= 2 and (ep/'canh.py').exists():
                self.assertTrue(loi(ep)[-1].rstrip().endswith('?'), f'3D {ep.name}: câu cuối không hỏi người xem')

    def test_tap_3d_dung_xuong_chung(self):
        for ep in S3.glob('ep*'):
            if so(ep) >= 2: self.assertFalse((ep/'film.py').exists(), f'{ep.name}: viết canh.py, không chép film.py')

    def test_duong_ve_khong_bi_day_khoi_khung(self):
        for ep in S3.glob('ep*'):
            f = ep/'canh.py'
            if not f.exists(): continue
            t = f.read_text('utf-8')
            for ten in re.findall(r'^(\w+)\s*=\s*C\.limb\(', t, re.M):
                self.assertNotRegex(t, r'LOOSE(\.append\(|\s*\+=\s*\[[^\]]*\b)'+ten+r'\b', f'{ep.name}: {ten} phải vào HIDE')

    def test_may_quay_doi_kieu(self):
        may, vong = hang_so(S3/'xuong.py', 'MAY'), hang_so(S3/'xuong.py', 'VONG')
        self.assertGreaterEqual(len(set(vong)), 5)
        for a, b in zip(vong, vong[1:]+vong[:1]):
            self.assertIn(a, may); self.assertNotEqual(a, b)

    def test_boi_canh_chi_tiet_khong_vien(self):
        t = (S3/'boi_canh.py').read_text('utf-8')
        for v in re.findall(r'\bline=([\d.]+)', t): self.assertEqual(float(v), 0, 'đồ nền không viền')

    def test_so_bat_khong_de_len_mat(self):
        g = runpy.run_path(str(S3/'hieu_ung.py'))
        x, y = g['vi_tri_so'](1920)
        self.assertLess(x, 1920*.25); self.assertLess(y, 1080*.3)

    def test_da_xep_lich_thi_co_tu_khoa(self):
        for s in (ROOT/'series').iterdir():
            st, kw = s/'publish'/'state.json', s/'publish'/'keywords.json'
            if not st.exists(): continue
            k = json.loads(kw.read_text('utf-8')) if kw.exists() else {}
            for ten in json.loads(st.read_text('utf-8')):
                if not ten.startswith('ep'): continue
                ep = ten.split('-')[0]
                self.assertTrue(k.get(ep, {}).get('summary') and k[ep].get('tags'), f'{s.name} {ep}: thiếu mô tả hoặc từ khoá')


if __name__ == '__main__':
    unittest.main()
