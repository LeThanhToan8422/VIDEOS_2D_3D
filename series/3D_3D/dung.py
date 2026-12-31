"""Bộ dựng tập: mỗi câu đọc khai ai đứng đâu, làm gì, máy nhìn ai; bộ dựng lo diễn xuất, đóng khung, chuyển cảnh,
hiệu ứng, phụ đề và tiếng. Máy tự đóng khung theo hình thật của nhân vật nên không cắt đầu hay che mặt.

    python dung.py ep01                dựng cả tập -> output/ep01_FULL.mp4
    python dung.py ep01 xem [mã câu]   tờ khung xem thử (mỗi câu 3 khung)
    python dung.py ep01 doan a b       dựng thử đoạn giây a..b -> output/thu_doan.mp4

series/3D_3D/<tập>/dan_canh.py khai CANH = {mã câu: cau(...)}."""
import sys, os, hashlib, math, json, time, random, pathlib, subprocess, shutil, wave, importlib, multiprocessing as mp
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np, cairo, cv2
from PIL import Image
import nhan_vat as NV, ghep as G, may_quay as M
from dien import Vai

cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 30
BLENDER = r'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
NEN = pathlib.Path.home()/'tdk_work'/'3D_3D'/'nen'
CAO = dict(be=2.45, me=2.85, khang=2.5, na=2.3, co=2.9, bo=3.0, thay=2.95, mc=2.8, ban=2.75, meo=1.25)
NGOAI = ('pho', 'san_truong', 'san_van_dong', 'tiem')        # cảnh ngoài trời: ánh sáng nắng, có chim
SANG = {'pho': 'pho', 'san_truong': 'pho', 'san_van_dong': 'pho', 'tiem': 'pho'}


# ---------------------------------------------------------------- khai báo dàn cảnh
def n(ai, cho, dang='dung', mat='vui', **kw):
    """một nhân vật: n('me', 'phai', 'dep', 'gian', turn=-.5, mieng='het', dong='nhay', cam='dep', dx=, dz=, rot=, neo=, h=, ten=)"""
    return dict(kw, ai=ai, cho=cho, pose=dang, expr=mat)


def b(u, may=None, fx=(), **doi):
    """một nhịp: tại u (0..1 của câu) đổi máy, thêm hiệu ứng, đổi dáng/mặt: me=dict(pose='ngon', expr='gian')"""
    return dict(u=u, may=may, fx=list(fx), doi=doi)


def cau(bo, ai, *nhip, may='rong', goc='rong', gio=None, anh=None):
    return dict(bo=bo, goc=goc, ai=ai, nhip=list(nhip), may=may, anh=anh, gio=gio)


# ---------------------------------------------------------------- bối cảnh
def bo_json(ten): return json.loads((HERE/'bo'/(ten+'.json')).read_text('utf-8'))


def dung_nen(cac):
    """render nền còn thiếu: cac = {(bộ, góc)}"""
    for ten, goc in sorted(cac):
        d = NEN/ten
        if (d/(goc+'.png')).exists() and (d/(goc+'_ban.png')).exists(): continue
        d.mkdir(parents=True, exist_ok=True)
        j = d/'goc.json'; j.write_text(json.dumps(bo_json(ten)['goc']), 'utf-8')
        print('NEN', ten, goc, flush=True)
        r = subprocess.run([BLENDER, '-b', '-P', str(HERE/f'nen_{ten}.py'), '--', str(d), str(j), goc], capture_output=True, text=True, encoding='utf-8', errors='replace',
                           env=dict(os.environ, NEN_TO='2'))
        if not (d/(goc+'_ban.png')).exists(): raise SystemExit(f'Blender lỗi ở nền {ten}/{goc}:\n'+r.stdout[-2500:]+r.stderr[-2500:])


_NEN = {}


def nen(ten, goc):
    k = (ten, goc)
    if k not in _NEN:
        if len(_NEN) > 2: _NEN.pop(next(iter(_NEN)))
        _NEN[k] = G.load(NEN/ten, goc)
    return _NEN[k]


# ---------------------------------------------------------------- đồ cầm tay
def _dep(cr, hl, hr):
    cr.save(); cr.translate(*hr); cr.rotate(.55); cr.translate(0, 3); cr.scale(.86, .86)
    def de(k):
        NV.path(cr, (0, 1*k), (-5*k, 1*k, -6*k, -7*k, -4.6*k, -13*k), (-3.6*k, -18*k, -10*k, -23*k, -9.5*k, -30*k), (-9*k, -39*k, 8*k, -40*k, 9.8*k, -31*k),
                (11*k, -24*k, 3.6*k, -18*k, 4.6*k, -12*k), (6*k, -6*k, 5*k, 1*k, 0, 1*k))
    de(1.08); NV.paint(cr, '#ffd23f', 2.4)
    cr.save(); cr.translate(0, -3.2); de(.78); NV.col(cr, '#ffeaa0'); cr.fill(); cr.restore()
    for a, c in ((-8.2, -22), (8.4, -22)):
        NV.line(cr, [(a, c), (a*.35, -29), (0, -33)], 5.0, curve=True); NV.line(cr, [(a, c), (a*.35, -29), (0, -33)], 3.0, '#e8342c', curve=True)
    NV.ell(cr, 0, -33, 2.0, 2.0); NV.col(cr, '#2a1712'); cr.fill()
    cr.restore(); NV.hand(cr, hr, -1.2, 'fist')


def _hop(cr, x, y, w, h, mau, lw=2.0):
    NV.path(cr, (x-w/2, y-h/2), (x+w/2, y-h/2), (x+w/2, y+h/2), (x-w/2, y+h/2)); NV.paint(cr, mau, lw)


def _tay(cr, hl, hr, mot=True):
    return hr


def _may(cr, hl, hr):                       # điện thoại quay
    cr.save(); cr.translate(hr[0]+3, hr[1]-3); cr.rotate(.12)
    _hop(cr, 0, 0, 13, 24, '#2b2f3c'); NV.ell(cr, -2.5, -8, 2.2, 2.2); NV.paint(cr, '#5fd0ff', 1.0); NV.ell(cr, 3, -8, 1.3, 1.3); NV.col(cr, '#ff3b30'); cr.fill()
    cr.restore(); NV.hand(cr, hr, 3.0, 'fist')


def _cam(ve):
    """đồ cầm tay phải: vẽ quanh bàn tay rồi vẽ nắm tay đè lên"""
    def f(cr, hl, hr):
        cr.save(); cr.translate(*hr); cr.scale(.78, .78); ve(cr); cr.restore(); NV.hand(cr, hr, -1.4, 'fist')
    return f


def _ve_phongbi(cr):
    _hop(cr, 4, -10, 30, 20, '#f6e2b0'); NV.line(cr, [(-11, -20), (4, -9), (19, -20)], 1.6); NV.ell(cr, 4, -9, 3.5, 3.5); NV.paint(cr, '#e8342c', 1.0)
def _ve_mic(cr):
    NV.line(cr, [(0, 2), (3, -11)], 5.0); NV.ell(cr, 4, -15, 6, 6.5); NV.paint(cr, '#4a4a58', 2.0); NV.line(cr, [(0, -15), (8, -15)], .9, '#c8c8d8')
def _ve_sach(cr):
    _hop(cr, 5, -9, 22, 27, '#4a6fd0'); _hop(cr, 6, -14, 13, 7, '#fffaec', 1.0); NV.line(cr, [(-3, -22), (-3, 4)], 1.6)
def _ve_tranh(cr):
    _hop(cr, 6, -16, 34, 28, '#fffaf0', 2.4); NV.ell(cr, 2, -20, 8, 8); NV.paint(cr, '#ffd9b8', 1.4); NV.ell(cr, 4, -18, 5, 4); NV.paint(cr, '#d99a5b', 1.4)
    NV.line(cr, [(-9, -4), (20, -4)], 2.0, '#3fa34d'); NV.ell(cr, 17, -20, 4, 4); NV.paint(cr, '#ff9ec4', 1.2)
def _ve_giay(cr): _hop(cr, 6, -8, 18, 24, '#fffdf4'); [NV.line(cr, [(0, y), (12, y)], 1.0, '#7a8ab0') for y in (-14, -9, -4)]
def _ve_but(cr): _hop(cr, 6, -10, 24, 18, '#fffdf4'); NV.line(cr, [(10, -18), (18, -28)], 3.2, '#ffb400')
def _ve_bat(cr):
    NV.path(cr, (-10, -8), (16, -8), (14, 4, 8, 6, 3, 6), (-2, 6, -8, 4, -10, -8)); NV.paint(cr, '#f4f7fb', 2.0); NV.ell(cr, 3, -8, 13, 3.4); NV.paint(cr, '#ffdf9a', 1.4)
def _ve_dua(cr): NV.line(cr, [(0, 0), (20, -22)], 2.2, '#8a5a2a'); NV.line(cr, [(2, 3), (24, -18)], 2.2, '#8a5a2a')
def _ve_thit(cr): _ve_dua(cr); NV.ell(cr, 23, -21, 8, 6); NV.paint(cr, '#b0522a', 1.8); NV.ell(cr, 21, -23, 3, 1.8); NV.col(cr, '#f2a878'); cr.fill()
def _ve_rau(cr):
    for dx, g in ((-3, -.5), (3, 0), (9, .5), (1, .25)):
        NV.line(cr, [(0, 0), (dx, -16)], 2.4, '#3fa34d'); NV.ell(cr, dx+g*4, -19, 5, 7); NV.paint(cr, '#4fc45a', 1.2)
def _ve_banh(cr): NV.ell(cr, 8, -8, 17, 7.5); NV.paint(cr, '#e0a04a', 2.0); NV.line(cr, [(-4, -10), (20, -10)], 2.6, '#5fbf4a')
def _ve_banhkem(cr):
    _hop(cr, 8, -8, 30, 16, '#ffd9e6'); NV.line(cr, [(-7, -16), (23, -16)], 5, '#ff7aa8'); NV.line(cr, [(8, -16), (8, -27)], 3, '#ffffff'); NV.ell(cr, 8, -31, 3, 4.5); NV.paint(cr, '#ffb400', 1.0)
def _ve_da(cr):
    NV.path(cr, (-6, -2), (-3, -16), (9, -19), (18, -9), (13, 3), (1, 5)); NV.paint(cr, '#9a96a6', 2.2); NV.line(cr, [(1, -11), (8, -14)], 1.4, '#d0ccda')
def _ve_lon(cr):
    NV.ell(cr, 7, -10, 17, 13); NV.paint(cr, '#ff9ec4', 2.0); NV.ell(cr, 21, -10, 5, 6); NV.paint(cr, '#ff7fae', 1.6); NV.ell(cr, 13, -15, 1.6, 1.6); NV.col(cr, NV.INK); cr.fill()
    NV.path(cr, (4, -21), (8, -29), (12, -21)); NV.paint(cr, '#ff9ec4', 1.4); _hop(cr, 3, -22, 9, 2.4, '#7a3a4a', .8)
def _ve_day(cr): NV.line(cr, [(0, 0), (10, -40), (22, -80)], 1.8, '#fff1d6', curve=True)
def _ve_thu(cr): _hop(cr, 6, -12, 30, 38, '#fff4d0'); [NV.line(cr, [(-4, y), (16, y)], 2.0, c) for y, c in ((-25, '#e8342c'), (-17, '#3a5aa0'), (-10, '#3a5aa0'), (-3, '#3a5aa0'))]
def _ve_choi(cr):
    _hop(cr, 6, -8, 30, 16, '#2b2f3c'); _hop(cr, 6, -8, 16, 11, '#5fd0ff', 1.0); NV.ell(cr, -4, -8, 2.4, 2.4); NV.col(cr, '#ff3b30'); cr.fill(); NV.ell(cr, 17, -8, 2.4, 2.4); NV.col(cr, '#ffd23f'); cr.fill()

DO = dict(dep=_dep, may=_may, phongbi=_cam(_ve_phongbi), mic=_cam(_ve_mic), sach=_cam(_ve_sach), tranh=_cam(_ve_tranh), giay=_cam(_ve_giay), but=_cam(_ve_but),
          bat=_cam(_ve_bat), dua=_cam(_ve_dua), thit=_cam(_ve_thit), rau=_cam(_ve_rau), banh=_cam(_ve_banh), banhkem=_cam(_ve_banhkem), da=_cam(_ve_da),
          lon=_cam(_ve_lon), day=_cam(_ve_day), thu=_cam(_ve_thu), choi=_cam(_ve_choi))


# ---------------------------------------------------------------- tự đổi dáng cho khỏi đứng hình
DANG_THEM = {'cuoi': ('vay', 'mung'), 'vui': ('vay', 'ngon'), 'cuoito': ('mung', 'vay'), 'gian': ('chi', 'khoanh'), 'ranh': ('ngon', 'khoanh'),
             'nghi': ('cam', 'ngon'), 'soc': ('hoang', 'dung'), 'so': ('hoang', 'om'), 'buon': ('om', 'dung'), 'khoc': ('om', 'hoang'), 'thuong': ('om', 'vay')}


def lam_dong(keys, a, t1, seed):
    """câu dài: cứ khoảng 0,9 giây chen một mốc đổi hướng người (và dáng tay nếu đang đứng không, không cầm gì)"""
    if a['ai'] == 'meo' or a['pose'] in ('bam', 'di', 'chay'): return keys
    keys = sorted(keys, key=lambda k: k[0]); st = {}; full = []
    for t, d in keys:
        st = dict(st, **d); full.append((t, dict(st)))
    out = []; r = random.Random(seed)
    for j, (t, d) in enumerate(full):
        out.append((t, d))
        het = full[j+1][0] if j+1 < len(full) else t1
        u = t+.45+r.random()*.2; n = 0
        while u < het-.3:
            them = dict(d)
            if True:
                them['turn'] = max(-.7, min(.7, d.get('turn', 0.0)+(.5 if d.get('turn', 0.0) <= 0 else -.5)*(1 if n % 2 == 0 else .4)))
                if n % 2 == 0 and not a.get('cam') and d.get('pose', 'dung') in ('dung', 'chongnanh', 'khoanh', 'cam', 'vay', 'ngon', 'chi', 'mung'):
                    ds = [x for x in DANG_THEM.get(d.get('expr', 'vui'), ('ngon', 'vay')) if x != d.get('pose')]
                    them['pose'] = ds[(seed+n//2) % len(ds)]
            out.append((u, them)); u += .55+r.random()*.2; n += 1
    return out


# ---------------------------------------------------------------- một câu đã dựng
class Cau:
    def __init__(self, i, l, spec, truoc):
        self.i, self.l, self.s, self.t0, self.t1 = i, l, spec, l['from'], l['to']
        d = self.t1-self.t0
        self.cho = bo_json(spec['bo']).get('cho', {})
        self.cam = bo_json(spec['bo'])['goc'][spec['goc']]
        self.vai = {}
        for a in spec['ai']:
            ten = a.get('ten', a['ai'])
            keys = [(self.t0, {k: a[k] for k in ('pose', 'expr', 'turn', 'mieng', 'look', 'manh') if k in a})]
            for nh in spec['nhip']:
                if ten in nh['doi']: keys.append((self.t0+nh['u']*d, {k: v for k, v in nh['doi'][ten].items() if k in ('pose', 'expr', 'turn', 'mieng', 'look', 'manh')}))
            keys = lam_dong(keys, a, self.t1, sum(map(ord, ten))+i*7)
            self.vai[ten] = Vai(keys, seed=sum(map(ord, ten))+i*7)
        self.nhip = [(self.t0+nh['u']*d, nh) for nh in spec['nhip']]

    def thuoc(self, a, T, ten):
        """thuộc tính của một nhân vật tại T, tính cả các nhịp đổi"""
        d = dict(a)
        for at, nh in self.nhip:
            if at <= T and ten in nh['doi']: d.update(nh['doi'][ten]); d['_tu'] = at
        return d

    def vi_tri(self, d, T):
        p = list(self.cho.get(d['cho'], self.cho.get('giua', (0, 0, 0)))) if isinstance(d['cho'], str) else list(d['cho'])
        p[0] += d.get('dx', 0.0); p[1] += d.get('dy', 0.0); p[2] += d.get('dz', 0.0)
        return p

    def actors(self, T, chi=None):
        out = []
        for a in self.s['ai']:
            ten = a.get('ten', a['ai'])
            if chi and ten not in chi: continue
            d = self.thuoc(a, T, ten); ai = d['ai']
            if d.get('an'): continue
            kq = self.vai[ten].luc(T)
            p = self.vi_tri(d, T); san = [p[0], p[1], 0.0]
            h = d.get('h', CAO[ai]); rot = d.get('rot', 0.0); ph = kq['phase']*6.28; dong = d.get('dong')
            u = T-d.get('_tu', self.t0)
            if dong == 'nhay': k = abs(math.sin(T*6.0+ph)); p[2] += .34*k; kq['co'] += .09*(k-.55)
            elif dong == 'tho': kq['co'] += .022*math.sin(T*4.2+ph)
            elif dong == 'cuoi': k = abs(math.sin(T*8.2+ph)); p[2] += .13*k; kq['co'] += .08*(k-.5); kq['nod'] += .09*math.sin(T*16)
            elif dong == 'run': p[0] += .035*math.sin(T*47); kq['nod'] += .03*math.sin(T*39)
            elif dong == 'bay': p[2] += .16*math.sin(T*2.3+ph); p[0] += .08*math.sin(T*1.4+ph); rot += .09*math.sin(T*1.7+ph)
            elif dong == 'lac': rot += .2*math.sin(T*3.4)+.07*math.sin(T*7.3)
            elif dong == 'xoay':
                p[0] += d.get('ban_kinh', 1.3)*math.sin(T*2.6); p[2] += .2*math.sin(T*5.2)+h*.5; rot += T*4.0; d = dict(d, neo=(0, -50))    # xoay quanh giữa thân, không quét xuống đáy khung
            elif dong == 'gio': rot += .55+.25*math.sin(T*13); p[0] += .2*math.sin(T*9)
            elif dong == 'len': p[2] += u*d.get('toc', .9); rot += .12*math.sin(T*2.6)
            elif dong == 'xuong': p[2] -= min(d.get('sau', .8), u*.8)
            if d.get('tu_x') is not None:                                    # đi hoặc chạy vào chỗ
                dur = d.get('di_giay', 1.1); v = min(1.0, max(0.0, (T-self.t0)/dur))
                if v < 1: p[0] = d['tu_x']+(p[0]-d['tu_x'])*v; kq['pose'] = (d.get('kieu', 'di'),)*2+(1.0,); kq['turn'] = .7 if p[0] > d['tu_x'] else -.7
            if ai != 'meo' and dong not in ('bay', 'len', 'xoay', 'gio', 'lac'):    # đứng cũng phải thở, lắc người, gật gù
                kq['co'] += .03*math.sin(T*5.2+ph); kq['nod'] += .055*math.sin(T*2.9+ph*2); kq['turn'] += .11*math.sin(T*2.1+ph); p[0] += .045*math.sin(T*1.9+ph)
            if ai != 'meo' and dong in (None, 'tho') and d.get('tu_x') is None:         # cứ khoảng một giây nhún bật một cái
                k = max(0.0, math.sin(T*5.4+ph*1.7))**6*(1 if math.sin(T*1.35+ph) > 0 else 0)
                p[2] += .22*k; kq['co'] += .1*(k-.3*(k > 0)); kq['nod'] += .12*k
            act = dict(kq, who=ai, pos=tuple(p), h=h, rot=rot, ten=ten, song=True)
            troi = dict(bay='bay', len='vot', xoay='xoay', gio='vot', xuong='roi').get(dong) or ('bay' if p[2] > .6 and dong != 'nhay' else None)
            if troi and ai != 'meo': act['troi'] = troi
            if p[2] < 3.2 or d.get('bong'): act['floor'] = tuple(san)       # bay vẫn còn bóng dưới sàn, càng cao càng nhạt
            if 'neo' in d: act['neo'] = d['neo']
            if d.get('cam') == 'but':                                        # tay vẽ nguệch ngoạc
                act['truoc'] = lambda cr, hl, hr, T=T: DO['but'](cr, hl, (hr[0]+3.2*math.sin(T*15), hr[1]+1.6*math.sin(T*23)))
            elif d.get('cam'): act['truoc'] = DO[d['cam']]
            out.append(act)
        return out

    def hop(self, T, ten):
        """khung bao thật (toạ độ khung gốc) của các nhân vật cần nhìn"""
        x0 = y0 = 1e9; x1 = y1 = -1e9
        for a in self.actors(T, ten):
            x, y, ppm = G.project(a['pos'], self.cam); k = a['h']*ppm/100.0
            r = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None); cr = cairo.Context(r)
            cr.translate(x, y); cr.rotate(a['rot']); cr.scale(k, k)
            ve_nguoi(cr, a, T)
            ex, ey, ew, eh = r.ink_extents()
            if ew <= 0: continue
            x0, y0, x1, y1 = min(x0, ex), min(y0, ey), max(x1, ex+ew), max(y1, ey+eh)
        return None if x1 < x0 else (x0, y0, x1, y1)

    def khung(self, may, T):
        """lệnh máy -> (fx, fy, phóng). 'rong' | 'me' | 'me+be' | 'mat:me' (cận mặt) | (fx, fy, z)"""
        if not isinstance(may, str): return may
        if may == 'rong': return (W/2, H/2+40, 1.04)
        if may == 'xa': return (W/2, H/2, 1.0)
        mat = may.startswith('mat:')
        hp = self.hop(T+.25, may[4 if mat else 0:].split('+'))
        if not hp: return (W/2, H/2, 1.05)
        x0, y0, x1, y1 = hp
        if mat: y1 = y0+(y1-y0)*.66; z = min(W*.6/(x1-x0), H*.68/(y1-y0))
        else:
            if '+' not in may: y1 = y0+(y1-y0)*.84                  # một người: khung nửa người cho rõ mặt
            z = min(W*.82/(x1-x0), H*.76/(y1-y0))
        z = min(2.3, max(1.04, z))
        return ((x0+x1)/2, (y0+y1)/2+H*.05/z, z)                      # chừa dải dưới cho phụ đề

    def may_quay(self):
        khoa = []; rung = []; goc = (self.i % 3-1)*.018
        cur = self.s['may']; fx, fy, z = self.khung(cur, self.t0)
        d = self.t1-self.t0
        khoa.append((self.t0, fx, fy, z*.93 if z > 1.15 else z, goc*.5, 0, M.muot))
        dich = (fx, fy, z, min(2.6, d*.8))
        if mot_nguoi(cur):
            het = next((at for at, nh in self.nhip if nh['may'] is not None), self.t1)
            a2, c2, e2 = self.khung(cur, max(self.t0, het-.3))
            if math.hypot(a2-fx, c2-fy) > 40: dich = (a2, c2, min(z, e2), max(.3, het-self.t0))
        khoa.append((self.t0+.02, dich[0], dich[1], dich[2]*1.05, goc, dich[3], M.muot))         # đẩy vào chậm
        for j, (at, nh) in enumerate(self.nhip):
            if nh['may'] is not None:
                a, c, e = self.khung(nh['may'], at)
                r = -goc*1.6 if j % 2 == 0 else goc*1.6
                if mot_nguoi(nh['may']):                             # cận: cắt thẳng rồi đẩy vào
                    het = self.nhip[j+1][0] if j+1 < len(self.nhip) else self.t1        # người đang đi/bay thì máy bám theo tới hết cú
                    a2, c2, e2 = self.khung(nh['may'], max(at, het-.3))
                    khoa.append((at, a, c, e, r, 0, M.muot))
                    khoa.append((at+.02, a2, c2, min(e, e2)*1.08, r*.5, max(.3, het-at) if math.hypot(a2-a, c2-c) > 40 else 2.2, M.muot))
                else:                                                # khung rộng cũng không đứng yên: chuyển tới rồi trôi vào tiếp
                    khoa.append((at, a, c, e, r, .42, M.muot))
                    khoa.append((at+.44, a, c-(60 if nh['may'] == 'xa' else 0), e*(1.13 if nh['may'] == 'xa' else 1.07), r*.3, 2.4, M.muot))
            for f in nh['fx']:
                if f[0] in ('va', 'loe'): rung.append((at, 24))
                elif f[0] in ('gian', 'no'): rung.append((at, 10))
        khoa.sort(key=lambda k: k[0])
        cuts = [(self.t0, cur)]+[(at, nh['may']) for at, nh in self.nhip if nh['may'] is not None]
        self.khuat = []
        for j, (at, m) in enumerate(cuts):
            het = cuts[j+1][0] if j+1 < len(cuts) else self.t1
            self.khuat.append((self.t0-9 if j == 0 else at, self.bi_cat(m, at) | self.bi_cat(m, max(at, het-.3))))
        return M.May(khoa, rung)

    def bi_cat(self, may, T):
        """người không được nhìn mà bị mép khung cắt dở thì giấu đi (chỉ đổi lúc cắt cảnh nên không thấy)"""
        if not mot_nguoi(may): return set()
        xem = may[4 if may.startswith('mat:') else 0:]
        fx, fy, z = self.khung(may, T); z *= 1.1       # tính cả cú đẩy máy vào sau lúc cắt
        x0, y0, x1, y1 = fx-W/2/z, fy-H/2/z, fx+W/2/z, fy+H/2/z
        an = set()
        for a in self.s['ai']:
            ten = a.get('ten', a['ai'])
            hp = None if ten == xem else self.hop(T+.25, [ten])
            if not hp: continue
            phan = max(0, min(x1, hp[2])-max(x0, hp[0]))*max(0, min(y1, hp[3])-max(y0, hp[1]))/max(1, (hp[2]-hp[0])*(hp[3]-hp[1]))
            if 0 < phan < .88: an.add(ten)
        return an

    def nguoi(self, T):
        an = next((s for at, s in reversed(self.khuat) if at <= T), set())
        return [a for a in self.actors(T) if a['ten'] not in an]


def mot_nguoi(may): return isinstance(may, str) and may not in ('rong', 'xa') and '+' not in may


def ve_nguoi(cr, a, T):
    """vẽ một nhân vật hoặc con mèo tại gốc đã đặt (dùng khi đo khung bao)"""
    if a['who'] == 'meo': NV.meo(cr, T, a['expr'][1] if isinstance(a['expr'], tuple) else a['expr'], a['phase']); return
    if a.get('neo'): cr.translate(-a['neo'][0], -a['neo'][1]*NV.CAST[a['who']]['tall'])
    kw = {k: a[k] for k in ('pose', 'expr', 'mouth', 'turn', 'look', 'phase', 'truoc', 'co', 'nod', 'troi') if k in a}
    if a.get('neo'): kw['tam'] = a['neo']
    NV.draw(cr, a['who'], T, grav=a.get('rot', 0.0), **kw)


# ghep.compose vẽ người qua NV.draw; con mèo đi cùng đường đó
_ve = NV.draw


def _draw(cr, who, t, **kw):
    if who == 'meo':
        e = kw.get('expr', 'vui'); NV.meo(cr, t, e[1] if isinstance(e, tuple) else e, kw.get('phase', 0.0))
    else: _ve(cr, who, t, **kw)


NV.draw = _draw
NV.CAST['meo'] = dict(tall=1.0)


# ---------------------------------------------------------------- cả tập
class Tap:
    def __init__(self, ep):
        sys.path.insert(0, str(HERE/ep))
        self.ep = ep; self.B = importlib.import_module('build'); self.CANH = importlib.import_module('dan_canh').CANH
        thieu = [l['shot'] for l in self.B.LINES if l['shot'] not in self.CANH]
        if thieu: raise SystemExit(f'thiếu dàn cảnh: {thieu}')
        self.L = self.B.LINES
        self.chu = M.moc_chu(self.L, self.B.CLIPS, self.B.SR)
        self.B.CAPS = []                                             # phụ đề mới thay phụ đề cũ
        self.work = pathlib.Path.home()/'tdk_work'/'3D_3D'/ep
        self._c = {}

    def cau(self, i):
        if i not in self._c:
            c = Cau(i, self.L[i], self.CANH[self.L[i]['shot']], None)
            if len(self._c) > 4: self._c.pop(next(iter(self._c)))
            self._c[i] = (c, c.may_quay())
        return self._c[i]

    def cac_nen(self): return {(c['bo'], c['goc']) for c in (self.CANH[l['shot']] for l in self.L)}

    def canh(self, i, T, them=1.0):
        c, may = self.cau(i); s = c.s; bo = s['bo']
        gio = 0.0
        if s['gio'] is not None:
            u = T-(c.t0+s['gio']*(c.t1-c.t0)); gio = 0.0 if u < 0 else min(1.0, u/.3)
        v = may.ma_tran(T, them, 9*gio)
        bg, fr = nen(bo, s['goc'])
        actors = c.nguoi(T)
        a = G.compose(bg, fr, c.cam, T, actors, s['anh'] or SANG.get(bo, 'bep'), may=v, mo=.9 if may._o(T)[2] < 1.3 else .5)
        if bo == 'lop' and s['goc'] == 'rong': a = quat_quay(a, v, T)
        a = vet_bay(a, c, v, T, actors)
        if bo in NGOAI: a = chim(a, v, T)
        if gio: a = la_bay(a, T, gio)
        a = np.asarray(G.to_image(a))
        a = M.tien_canh(a, v, T, [(30, 1080, .8)] if bo in NGOAI and i % 2 == 0 else [])
        do = 0.0; ve = []
        theo = {x['ten']: x for x in actors}
        for at, nh in c.nhip:
            u = T-at
            if u < 0: continue
            for f in nh['fx']:
                loai = f[0]; ten = f[1] if len(f) > 1 else None
                x, y = W/2, H/2
                if ten in theo:
                    hp = c.hop(at+.3, [ten])
                    if hp: x, y = (hp[0]+hp[2])/2, hp[1]+(hp[3]-hp[1])*.3
                    rx = (hp[2]-hp[0])/2 if hp else 80
                sx, sy = M.qua(v, x, y)
                zz = math.hypot(v[0][0], v[1][0])
                if loai == 'gian' and u < 1.3:
                    ve.append(lambda cr, sx=sx, sy=sy, u=u, zz=zz: M.gian(cr, sx+85*zz, sy-70*zz, max(.05, M.bat(u/.2))*(.8+.1*math.sin(T*19))*zz**.5)); do = max(do, math.sin(math.pi*min(1, u/.9))*.7)
                elif loai == 'no' and u < .7:
                    ve.append(lambda cr, sx=sx, sy=sy, u=u, zz=zz: M.no(cr, sx, sy, zz*.8*max(.05, M.bat(u/.2))))
                elif loai in ('tia', 'va') and u < .55:
                    ve.append(lambda cr, sx=sx, sy=sy, u=u: M.tia_toc_do(cr, sx, sy, math.sin(math.pi*u/.55), T))
        if ve: a = M.phu(a, lambda cr: [f(cr) for f in ve])
        if do: a = M.loang(a, do, (205, 30, 25))
        return a

    def chuyen(self, i):
        """kiểu chuyển từ câu i-1 sang câu i: đổi nơi thì lia hoặc lao xuyên, cùng nơi thì cắt"""
        if i == 0 or self.CANH[self.L[i]['shot']]['bo'] == self.CANH[self.L[i-1]['shot']]['bo']: return None
        return ('trai', 'xuyen', 'len')[sum(1 for j in range(1, i) if self.CANH[self.L[j]['shot']]['bo'] != self.CANH[self.L[j-1]['shot']]['bo']) % 3]

    def frame(self, T):
        i = next((k for k, l in enumerate(self.L) if T < l['to']), len(self.L)-1)
        dang = False; D = .1
        j = None
        if i and T-self.L[i]['from'] < D and self.chuyen(i): j = i
        elif i+1 < len(self.L) and self.L[i]['to']-T < D and self.chuyen(i+1): j = i+1
        if j:
            dang = True; kieu = self.chuyen(j); u = (T-self.L[j]['from']+D)/(2*D)
            if kieu == 'xuyen':
                v = u*2-1
                a = self.canh(j-1, T, 1+.8*(v+1)**2) if v < 0 else self.canh(j, T, 1+.5*(1-v)**2)
                a = M.nhoe_tam(a, 1-abs(v))
            else: a = M.lia(self.canh(j-1, T), self.canh(j, T), u, kieu)
        else: a = self.canh(i, T)
        c, _ = self.cau(i)
        for at, nh in c.nhip:
            if any(f[0] == 'loe' for f in nh['fx']) and 0 <= T-at < .09: a = (a+(255-a.astype(np.float32))*.35).astype(np.uint8)
        im = Image.fromarray(a)
        for at, nh in c.nhip:
            for f in nh['fx']:
                if f[0] == 'chu':                                    # ('chu', chữ, x, y, cỡ, màu, giây)
                    _, s, x, y, co, mau, lau = f
                    M.chu_nay(im, s, x, y, co, T-at, mau, 8 if x > W/2 else -8, .4, lau)
        im = self.B.overlay(im, T)
        if not dang: M.phu_de(im, self.chu, T)
        return np.asarray(im.convert('RGB'))

    def tieng(self, a0, a1, ra):
        x = self.B.soundtrack().astype(np.float32).copy()

        def add(at, s):
            k = max(0, int(at*M.SR)); s = s[:max(0, len(x)-k)]; x[k:k+len(s)] += s.astype(np.float32)
        for i, l in enumerate(self.L):
            if self.chuyen(i): add(l['from']-.14, M.vut())
            s = self.CANH[l['shot']]
            for nh in s['nhip']:
                at = l['from']+nh['u']*(l['to']-l['from'])
                for f in nh['fx']:
                    k = f[0]
                    if k == 'gian': add(at, M.bup(500, 180, .2, .2))
                    elif k == 'no': add(at, M.bup(300, 1100))
                    elif k == 'va': add(at, M.thum())
                    elif k == 'loe': add(at, M.thum(.5)); add(at+.02, M.boing(.2))
                    elif k == 'tia': add(at, M.vut(.22, .14))
                    elif k == 'chu': add(at, M.bup(420, 900, .12, .11))
                    elif k == 'boing': add(at, M.boing(.2))
                    elif k == 'ting': add(at, M.bup(1200, 1800, .25, .1))
            if s['gio'] is not None: add(l['from']+s['gio']*(l['to']-l['from']), M.gio_hu(min(3.0, (l['to']-l['from'])*(1-s['gio'])), .13))
        x = x[int(a0*M.SR):int(a1*M.SR)]
        with wave.open(str(ra), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(M.SR); w.writeframes((np.clip(x, -1, 1)*32767).astype(np.int16).tobytes())
        return ra


def quat_quay(a, v, T):
    """quạt trần quay: vệt nhoè đè lên hai cái quạt của nền lớp (toạ độ góc 'rong')"""
    def draw(cr):
        G.to_cairo(cr, v); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for x, y, rx, ry in ((533, 80, 150, 34), (1520, 36, 190, 40)):
            cr.save(); cr.translate(x, y); cr.scale(1.0, ry/rx)
            for i in range(3):
                g = T*11+i*2.094
                for k, al in enumerate((.55, .38, .24, .13)):
                    cr.new_path(); cr.arc(0, 0, rx*(.86-k*.04), g-(k+1)*.28, g-k*.28); cr.set_source_rgba(.75, .93, 1, al); cr.set_line_width(46-k*7); cr.stroke()
            cr.restore()
    s = G.layer(draw); return G.over(a, s[..., :3], s[..., 3])


def vet_bay(a, c, v, T, actors):
    """người đang xoay hoặc bay vọt có vệt gió bám theo đường bay"""
    ten = [x['ten'] for x in actors if c.thuoc(next(q for q in c.s['ai'] if q.get('ten', q['ai']) == x['ten']), T, x['ten']).get('dong') in ('xoay', 'len')]
    if not ten: return a
    duong = {t: [] for t in ten}
    for k in range(3, 15):
        for x in c.actors(T-k*.028, ten):
            px, py, ppm = G.project(x['pos'], c.cam)
            duong[x['ten']].append((px, py-(0 if x.get('neo') else x['h']*ppm*.12), x['h']*ppm))

    def draw(cr):
        G.to_cairo(cr, v); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for d in duong.values():
            for lech, day in ((-.3, .05), (0.0, .035), (.3, .05)):
                for i, ((x0, y0, h), (x1, y1, _)) in enumerate(zip(d, d[1:])):
                    u = 1-i/len(d)
                    cr.move_to(x0+lech*h*.55, y0+lech*h*.2); cr.line_to(x1+lech*h*.55, y1+lech*h*.2)
                    cr.set_source_rgba(1, 1, 1, .45*u); cr.set_line_width(h*day*u*.5+1); cr.stroke()
    s = G.layer(draw); return G.over(a, s[..., :3], s[..., 3])


def chim(a, v, T):
    def draw(cr):
        G.to_cairo(cr, v); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(4.0); cr.set_source_rgba(.13, .16, .28, .75)
        for i, (x0, y0, k) in enumerate(((150, 120, .9), (60, 170, .7), (-70, 95, .55))):
            x = (x0+T*(62+9*i)) % 2300-150; y = y0+14*math.sin(T*1.7+i); f = math.sin(T*11+i*2)*13*k
            cr.move_to(x-24*k, y-f); cr.curve_to(x-13*k, y-10*k-f*.4, x-4*k, y-4*k, x, y); cr.curve_to(x+4*k, y-4*k, x+13*k, y-10*k-f*.4, x+24*k, y-f); cr.stroke()
    s = G.layer(draw); return G.over(a, s[..., :3], s[..., 3])


_R = random.Random(3)
LA = [(_R.random(), _R.random(), _R.random(), _R.choice(('#d99a2b', '#b8c232', '#e07a2a', '#ffd23f'))) for _ in range(34)]


def la_bay(im, T, g):
    def draw(cr):
        for a, c, k, mau in LA:
            x = ((a+T*(.25+k*.3)) % 1.15-.07)*W; y = c*H*.95+math.sin(T*5+a*9)*40; r = 8+k*14
            cr.save(); cr.translate(x, y); cr.rotate(T*(5+k*6)+a*6); NV.ell(cr, 0, 0, r, r*.5); NV.paint(cr, mau, 2.0); cr.restore()
        for i in range(11):
            a, c, k, _ = LA[i]; x = ((c+T*1.7) % 1.5-.25)*W; y = k*H
            cr.new_path(); cr.move_to(x, y); cr.curve_to(x+90, y-22, x+190, y+22, x+300, y-4); cr.set_source_rgba(1, 1, 1, .65*g); cr.set_line_width(5); cr.stroke()
    s = G.layer(draw); return G.over(im, s[..., :3], s[..., 3])


# ---------------------------------------------------------------- chạy
_TAP = None


def _khoi(ep):
    global _TAP
    _TAP = Tap(ep)


def _khung(T): return _TAP.frame(T)


def _ma_hinh(tap):
    """đổi mã hay dàn cảnh thì các đoạn đã dựng không còn dùng được"""
    h = hashlib.sha1()
    for f in sorted(list(HERE.glob('*.py'))+list((HERE/tap.ep).glob('*.py'))+list((HERE/'bo').glob('*.json'))): h.update(f.read_bytes())
    return h.hexdigest()[:10]


def _doan(tap, n0, n1, ra, so):
    """dựng khung n0..n1 thành một đoạn hình không tiếng"""
    tam = ra.with_suffix('.tam.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', str(tam)], stdin=subprocess.PIPE)
    try:
        with mp.Pool(so, initializer=_khoi, initargs=(tap.ep,)) as pool:
            for a in pool.imap(_khung, [f/FPS for f in range(n0, n1)], chunksize=6): p.stdin.write(a.tobytes())
    finally:
        p.stdin.close(); p.wait()
    if p.returncode: raise SystemExit('ffmpeg lỗi')
    tam.replace(ra)


def quay_phim(tap, a0, a1, ra, so=None):
    """dựng từng đoạn 30 giây: đứt giữa chừng (hết RAM, tắt máy) thì chạy lại chỉ làm tiếp đoạn còn thiếu.
    SO_LUONG=<số tiến trình ghép>, mặc định 2 để không tranh máy với việc khác."""
    so = so or int(os.environ.get('SO_LUONG', 2))
    n0, n1 = int(a0*FPS), int(a1*FPS); t0 = time.time()
    kho = tap.work/'doan'/f'{_ma_hinh(tap)}_{n0}_{n1}'; kho.mkdir(parents=True, exist_ok=True)
    cac = []
    for k, m in enumerate(range(n0, n1, FPS*30)):
        f = kho/f'{k:03d}.mp4'; cac.append(f)
        for lan in range(20):
            if f.exists(): break
            try: _doan(tap, m, min(n1, m+FPS*30), f, so)
            except MemoryError:
                print('hết RAM, đợi 3 phút rồi làm lại đoạn', k, flush=True); time.sleep(180)
        if not f.exists(): raise SystemExit(f'không dựng được đoạn {k}: máy hết RAM')
        print('TIEN_DO', (min(n1, m+FPS*30)-n0)*99//max(1, n1-n0), 'ghép khung', flush=True)
    wav = tap.tieng(a0, a1, tap.work/'tieng.wav')
    ds = kho/'ds.txt'; ds.write_text(''.join(f"file '{f.as_posix()}'\n" for f in cac), 'utf-8')
    tam = tap.work/'dang_dung.mp4'
    r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(ds), '-i', str(wav), '-c:v', 'copy',
                        '-af', 'alimiter=limit=0.8:level=false', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(tam)])
    if r.returncode: raise SystemExit('ffmpeg lỗi')
    ra.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(tam), str(ra))
    wav.unlink(); shutil.rmtree(tap.work/'doan')
    print('XONG', ra, 'giây ghép', round(time.time()-t0))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if os.name == 'nt':                                  # ưu tiên thấp, tiến trình con cũng theo: việc khác trên máy chạy trước
        import ctypes; k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)
    ep = sys.argv[1]; args = sys.argv[2:]
    tap = Tap(ep); dung_nen(tap.cac_nen() if not args[:1] == ['xem'] or len(args) == 1 else {(tap.CANH[m]['bo'], tap.CANH[m]['goc']) for m in args[1:]})
    if args[:1] == ['xem']:
        want = args[1:] or [l['shot'] for l in tap.L]
        o = []
        for m in want:
            l = next(x for x in tap.L if x['shot'] == m)
            for u in (.3, .8): o.append((m, Image.fromarray(tap.frame(l['from']+u*(l['to']-l['from']))).resize((384, 216))))
        tap.work.mkdir(parents=True, exist_ok=True)
        from PIL import ImageDraw
        for p in range(0, len(o), 36):
            s = Image.new('RGB', (2304, 216*((len(o[p:p+36])+5)//6)))
            for i, (m, im) in enumerate(o[p:p+36]):
                if i % 2 == 0: ImageDraw.Draw(im).text((6, 190), m, font=M.font(22), fill='cyan', stroke_width=3, stroke_fill='black')
                s.paste(im, ((i % 6)*384, (i//6)*216))
            s.save(tap.work/f'xem_{p//36:02d}.jpg', quality=88)
        print('xem', tap.work, (len(o)+35)//36, 'tờ')
    elif args[:1] == ['doan']:
        quay_phim(tap, float(args[1]), float(args[2]), HERE/'output'/'thu_doan.mp4')
    else:
        quay_phim(tap, 0.0, tap.B.TOTAL, HERE/'output'/f'{ep}_FULL.mp4')
