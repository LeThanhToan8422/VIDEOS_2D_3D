"""Dàn cảnh tập 2 (giá tiền trên đầu mọi thứ): mỗi mã câu trong lines.py một cảnh cho dung.py.
CÒN THIẾU: nền tiệm ve chai (VC) và cửa hàng xe đạp (XD) đang mượn tiệm đồ chơi, phải dựng nen_vechai.py, nen_xedap.py rồi đổi."""
import dung
from dung import n, b, cau
import nhan_vat as NV


def be(cho='giua', dang='dung', mat='vui', **kw): return n('be', cho, dang, mat, **kw)
def me(cho='phai', dang='dung', mat='vui', **kw): return n('me', cho, dang, mat, **kw)
def bo(cho='trai', dang='dung', mat='vui', **kw): return n('bo', cho, dang, mat, **kw)
def kh(cho='trai', dang='dung', mat='ranh', **kw): return n('khang', cho, dang, mat, **kw)
def na(cho='phai', dang='dung', mat='vui', **kw): return n('na', cho, dang, mat, **kw)
def co(cho='phai', dang='dung', mat='vui', **kw): return n('co', cho, dang, mat, **kw)
def th(cho='phai', dang='dung', mat='vui', **kw): return n('thay', cho, dang, mat, **kw)     # thầy, ông chủ ve chai
def chu_(cho='phai', dang='dung', mat='vui', **kw): return n('mc', cho, dang, mat, **kw)      # chú sưu tầm, chú bán xe
def ba(cho='phai', dang='dung', mat='vui', **kw): return n('ban', cho, dang, mat, **kw)       # cô bán bún, hàng xóm, người bán rau
def meo(cho='phai', mat='vui', **kw): return n('meo', cho, 'dung', mat, **kw)


def chu(u, s, x=1500, y=330, co_=150, mau='#ffe21f', lau=1.2): return b(u, fx=[('chu', s, x, y, co_, mau, lau)])
def gia(u, s, x=960, y=230, co_=96, mau='#7dff8a'): return chu(u, s, x, y, co_, mau, 2.0)    # nhãn giá lơ lửng


def B(ai, *nh, **kw): return cau('bep', ai, *nh, **kw)
def N(ai, *nh, **kw): return cau('phong_ngu', ai, *nh, **kw)
def K(ai, *nh, **kw): return cau('phong_khach', ai, *nh, **kw)
def L(ai, *nh, **kw): return cau('lop', ai, *nh, **kw)
def S(ai, *nh, **kw): return cau('san_truong', ai, *nh, **kw)
def P(ai, *nh, **kw): return cau('pho', ai, *nh, **kw)
def XD(ai, *nh, **kw): return cau('tiem', ai, *nh, goc=kw.pop('goc', 'tu'), **kw)
def VC(ai, *nh, **kw): return cau('tiem', ai, *nh, **kw)


# ---------------------------------------------------------------- đồ cầm tay riêng của tập
def _tem(cr):
    dung._hop(cr, 6, -12, 16, 18, '#fff4d0'); dung._hop(cr, 6, -12, 10, 12, '#5fd0ff', 1.0); NV.ell(cr, 6, -12, 2.6, 2.6); NV.paint(cr, '#ffb400', .8)
def _am(cr):
    NV.ell(cr, 8, -12, 13, 11); NV.paint(cr, '#d9923a', 2.0); NV.line(cr, [(19, -14), (27, -20)], 3.4, '#b9762a'); NV.line(cr, [(1, -21), (8, -29), (15, -21)], 2.6, '#8a5a2a', curve=True)
def _dongho(cr):
    dung._hop(cr, 8, -18, 22, 36, '#8a5a2a'); NV.ell(cr, 8, -26, 8, 8); NV.paint(cr, '#fffdf2', 1.4); NV.line(cr, [(8, -26), (8, -31)], 1.2); NV.line(cr, [(8, -26), (11, -26)], 1.2); NV.ell(cr, 8, -7, 3.4, 3.4); NV.paint(cr, '#f2b530', 1.0)
def _dai(cr):
    dung._hop(cr, 10, -12, 36, 24, '#7a5a40'); NV.ell(cr, 1, -12, 7.5, 7.5); NV.paint(cr, '#2b2f3c', 1.4); dung._hop(cr, 19, -16, 14, 7, '#ffe27a', 1.0); NV.line(cr, [(22, -24), (30, -38)], 1.4)
def _tien(cr):
    for k, c in enumerate(('#7ccf6a', '#8fd87c', '#a6e394')): dung._hop(cr, 6+k*2.5, -9-k*2.5, 26, 15, c, 1.4)
    NV.ell(cr, 11, -14, 4, 4); NV.paint(cr, '#fffdf2', 1.0)
def _kinh(cr):
    for x in (0, 15): NV.ell(cr, x, -10, 7, 6); NV.paint(cr, '#2b2f3c', 2.0)
    NV.line(cr, [(7, -11), (8, -11)], 1.8)
def _soi(cr):
    NV.ell(cr, 7, -8, 10, 8); NV.paint(cr, '#b9b4c4', 2.0); NV.line(cr, [(0, -10), (7, -6), (15, -9)], 1.8, '#f08a5a', curve=True)


dung.DO.update(tem=dung._cam(_tem), am=dung._cam(_am), dongho=dung._cam(_dongho), dai=dung._cam(_dai), tien=dung._cam(_tien), kinh=dung._cam(_kinh), soi=dung._cam(_soi))

NA_LUNG = dict(turn=.9, look=(1, .2))          # Na quay đi
CANH = {
# ---------------- mở đầu
'san': S([be('giua', 'om', 'so', cam='tien', dong='tho'), kh('trai', 'khoanh', 'ranh', turn=.5), na('xa', 'khoanh', 'buon', **NA_LUNG)], b(.4, 'mat:be'), b(.66, 'rong', be=dict(expr='buon')), may='be'),
'san2': S([kh('giua', 'nhay', 'ranh', cam='tranh', turn=-.2), be('phai', 'om', 'soc', cam='tien', turn=-.6)], b(.5, 'mat:khang', khang=dict(expr='cuoito')), may='khang+be'),
'san3': S([na('giua', 'khoanh', 'gian', **NA_LUNG), be('trai', 'om', 'buon', cam='tien', turn=.6)], b(.5, 'mat:na', [('gian', 'na')]), may='na+be'),
'san4': S([kh('trai', 'ngon', 'ranh', cam='tranh', mieng='noi', turn=.5), be('phai', 'om', 'so', cam='tien', turn=-.5)], b(.45, 'mat:khang'), chu(.55, '3 TRIỆU', 960, 220, 160), b(.8, 'be', be=dict(expr='soc')), may='khang+be'),
'quaylai': S([be('giua', 'om', 'nghi', cam='tien')], b(.35, 'mat:be', [('no', 'be')], be=dict(expr='soc')), chu(.62, '1 TUẦN TRƯỚC', 960, 220, 140), b(.62, 'xa', [('loe',)]), may='be'),
# ---------------- trước đó
'truoc': N([be('can', 'chongnanh', 'vui', cam='lon', mieng='cuoi')], b(.5, 'be', be=dict(pose='vay', expr='cuoito')), may='rong'),
'mo': XD([be('tu_trai', 'om', 'thuong', turn=.6, dong='tho')], b(.5, 'be', [('tia', 'be')], be=dict(expr='soc', pose='chi')), may='rong'),
'mo2': XD([be('tu_trai', 'cam', 'buon', turn=.5, cam='lon')], gia(.15, 'XE: 3 TRIỆU', 1450, 200), b(.55, 'be', be=dict(expr='buon', pose='om')), may='rong'),
'mo3': XD([be('tu_trai', 'dung', 'thuong', turn=.8, dong='tho'), chu_('tu_phai', 'lau', 'nghi', turn=-.6)], b(.35, 'be', be=dict(expr='cuoito')), b(.65, 'mc', mc=dict(expr='gian')), may='rong'),
'bep': B([me('phai', 'chi', 'vui', turn=-.4), be('trai', 'dung', 'nghi', turn=.4)], b(.45, 'mat:me'), b(.7, 'me+be', me=dict(pose='ngon', expr='cuoito')), may='me+be'),
'bep2': B([me('phai', 'cam', 'vui', turn=-.3, cam='but')], chu(.3, 'ĐƯỜNG~~~', 620, 260, 110, '#ffffff', 2.0), b(.55, 'mat:me', me=dict(expr='cuoito')), may='me'),
'bep3': B([be('trai', 'khoanh', 'nghi', turn=.3), me('phai', 'cam', 'vui', cam='but', turn=-.4)], b(.4, 'mat:be', be=dict(expr='ranh', mieng='noi')), may='be+me'),
# ---------------- khả năng xuất hiện
'sang': N([be('giua', 'dung', 'cuoito', look=(0, -1))], b(.35, 'mat:be', [('loe',)], be=dict(expr='soc')), gia(.6, '???', 960, 180, 150), may='be'),
'sang2': N([be('giua', 'chi_len', 'soc', look=(.6, -1))], gia(.1, 'BÓNG ĐÈN: 15 NGHÌN', 620, 190, 80), gia(.55, 'GỐI: 40 NGHÌN', 1350, 420, 80), b(.5, 'be', be=dict(pose='chi', turn=-.5)), may='rong'),
'sang3': N([be('giua', 'lau', 'soc')], b(.45, 'mat:be', be=dict(expr='nghi')), gia(.7, 'DÉP TRÁI: 2 NGHÌN', 960, 760, 80), b(.7, 'rong', be=dict(pose='chi', expr='soc')), may='be'),
'sang4': N([be('trai', 'chi', 'nghi', turn=.5), meo('phai', 'vui', h=1.5)], gia(.2, '— —', 960, 760), b(.5, 'meo', [('boing',)]), b(.8, 'be+meo', be=dict(expr='soc')), may='rong'),
'bo': N([bo('trai', 'chi_len', 'cuoito', mieng='noi', tu_x=-6.0, di_giay=.9), be('phai', 'dung', 'vui', turn=-.5)], b(.45, 'mat:bo', [('tia', 'bo')]), chu(.6, '"2 TRIỆU!"', 1400, 260, 120), may='bo+be'),
'bo2': N([bo('trai', 'vay', 'cuoito', turn=.3), be('phai', 'cam', 'nghi', turn=-.4)], gia(.15, '30 NGHÌN', 520, 200, 120, '#ff6a50'), b(.45, 'mat:be', be=dict(expr='soc')), b(.75, 'bo+be', be=dict(expr='cuoito', pose='giau')), may='bo+be'),
'me': B([be('giua', 'chay', 'soc', tu_x=-6.0, di_giay=1.0, kieu='chay')], gia(.3, 'NỒI: 120 NGHÌN', 1400, 240, 76), gia(.55, 'ĐŨA: 3 NGHÌN', 520, 330, 76), gia(.78, 'RAU: 8 NGHÌN', 1350, 560, 76), may='rong'),
'me2': B([me('phai', 'dung', 'vui', turn=-.3, dong='tho'), be('trai', 'cam', 'nghi', turn=.5)], b(.35, 'mat:me', [('ting',)]), b(.7, 'me+be', be=dict(expr='soc', pose='chi')), may='me'),
'me3': B([be('trai', 'gap', 'nghi', turn=.4, cam='dua'), me('phai', 'dung', 'thuong', turn=-.4)], b(.45, 'mat:be', be=dict(expr='ranh')), b(.7, 'me+be', be=dict(expr='cuoito', mieng='cuoi')), may='be+me'),
'guong': N([be('giua', 'cam', 'nghi')], b(.3, 'mat:be', be=dict(look=(0, 0))), b(.66, 'be', be=dict(pose='lau', expr='buon')), may='be'),
'guong2': N([be('giua', 'hoang', 'soc', mieng='noi')], b(.5, 'mat:be', be=dict(expr='nghi')), chu(.6, 'GIÁ CỦA BẠN: ?', 960, 200, 110), may='be'),
# ---------------- thử nghiệm
'thu': P([be('trai', 'di', 'ranh', tu_x=-6.0, di_giay=1.4), ba('phai', 'vay', 'vui', turn=-.5, cam='bat')], b(.5, 'mat:be', be=dict(pose='cam', expr='nghi')), may='rong'),
'thu2': P([ba('phai', 'chi', 'vui', turn=-.5, cam='bat', mieng='noi'), be('trai', 'dung', 'nghi', turn=.5)], gia(.1, '30 NGHÌN', 1400, 260), b(.55, 'mat:be', be=dict(expr='soc')), may='ban+be'),
'thu3': P([ba('phai', 'vay', 'vui', turn=-.4, mieng='noi'), be('trai', 'chi', 'nghi', turn=.5)], gia(.1, 'BÀN GÃY: 0 ĐỒNG', 960, 250, 90, '#ffffff'), b(.55, 'mat:ban', ban=dict(expr='cuoito')), may='rong'),
'thu4': P([be('giua', 'cam', 'nghi')], b(.25, 'mat:be', [('ting',)], be=dict(expr='soc')), b(.6, 'be', be=dict(pose='ngon', expr='ranh', mieng='noi')), may='be'),
'thu5': P([be('giua', 'khoanh', 'ranh')], b(.45, 'mat:be', [('tia', 'be')]), b(.75, 'xa', be=dict(pose='chongnanh')), may='be'),
'vechai': VC([be('giua', 'di', 'cuoito', tu_x=-6.0, di_giay=1.8)], b(.55, 'be', be=dict(pose='vay', expr='vui')), may='rong'),
'tem': VC([be('giua', 'chi', 'soc', turn=.4)], gia(.55, '200 NGHÌN', 1350, 300, 130), b(.6, 'mat:be', [('loe', 'be')]), may='rong'),
'tem2': VC([th('phai', 'vay', 'cuoito', turn=-.5, mieng='noi'), be('giua', 'gap', 'ranh', cam='tem', turn=.4)], b(.5, 'mat:thay'), b(.75, 'mat:be', be=dict(expr='cuoito')), may='thay+be'),
'tem3': VC([chu_('phai', 'gap', 'cuoito', cam='tien', turn=-.5), be('giua', 'gap', 'vui', cam='tem', turn=.5)], b(.5, 'mat:mc', [('ting',)]), may='mc+be'),
'tem3b': N([be('giua', 'om', 'soc', cam='lon')], b(.45, 'mat:be', [('loe', 'be')], be=dict(expr='cuoito')), may='be'),
'truyen': VC([be('giua', 'cam', 'ranh', cam='sach', turn=.3)], gia(.6, '15 NGHÌN → 300 NGHÌN', 960, 220, 90), b(.6, 'be', be=dict(expr='cuoito')), may='rong'),
'truyen2': N([be('giua', 'mung', 'cuoito', cam='tien', dong='nhay')], b(.45, 'mat:be', [('ting',)]), may='be'),
'am': VC([th('phai', 'chi', 'vui', turn=-.5), be('giua', 'om', 'ranh', cam='am', turn=.4)], b(.4, 'thay+be', thay=dict(pose='vay', mieng='noi')), b(.75, 'mat:be', [('ting',)], be=dict(expr='cuoito')), may='rong'),
'am2': N([be('giua', 'gap', 'cuoito', cam='tien')], chu(.05, '1 TRIỆU', 1450, 260, 150), b(.4, 'mat:be', be=dict(expr='soc')), b(.7, 'be', be=dict(pose='mung', expr='cuoito', dong='nhay')), may='be'),
# ---------------- leo thang
'lop': L([be('giua', 'chongnanh', 'ranh'), kh('trai', 'dung', 'nghi', turn=.4), na('phai', 'dung', 'vui', turn=-.4)], b(.4, 'mat:be', [('tia', 'be')]), b(.75, 'rong', be=dict(pose='khoanh')), may='rong'),
'lop2': L([co('phai', 'cam', 'thuong', turn=-.4, cam='but'), th('trai', 'chongnanh', 'cuoito', turn=.4), be('giua', 'chi', 'nghi', turn=.5)], gia(.15, 'HỘP BÚT: 20 NGHÌN', 1350, 230, 80), b(.55, 'thay', be=dict(turn=-.5)), gia(.62, 'HÀNG GIẢM GIÁ', 620, 230, 80, '#ff6a50'), may='rong'),
'lop3': L([kh('phai', 'chongnanh', 'cuoito', turn=-.4, cam='kinh', mieng='noi'), be('trai', 'cam', 'nghi', turn=.5)], b(.35, 'mat:khang'), gia(.65, '8 NGHÌN', 1400, 230, 120, '#ff6a50'), b(.7, 'khang+be', be=dict(expr='soc')), may='khang'),
'lop4': L([be('giua', 'om_bung', 'cuoito', mieng='cuoi', dong='cuoi'), kh('phai', 'khoanh', 'nghi', turn=-.5)], b(.4, 'mat:be'), b(.72, 'khang+be', khang=dict(expr='gian')), may='be+khang'),
'na': S([na('phai', 'vay', 'cuoito', tu_x=6.0, di_giay=1.0, kieu='chay', cam='soi', mieng='noi'), be('giua', 'cam', 'nghi', turn=.4)], b(.55, 'mat:na', [('ting',)]), may='na+be'),
'na2': S([na('phai', 'om', 'thuong', turn=-.5, cam='soi'), be('giua', 'chi', 'nghi', turn=.5, mieng='noi')], gia(.1, '0 ĐỒNG', 1450, 260, 100, '#ffffff'), b(.5, 'mat:be', be=dict(expr='ranh')), b(.8, 'na', na=dict(expr='soc')), may='na+be'),
'na3': S([na('giua', 'om', 'buon', cam='soi', mieng='noi')], b(.4, 'mat:na'), b(.7, 'na', na=dict(pose='giau', cam=None, mieng=None)), may='na'),
'dongho': VC([be('giua', 'cam', 'nghi', look=(-.4, -.8))], b(.35, 'mat:be', be=dict(expr='ranh')), b(.7, 'rong', be=dict(pose='chi_len')), may='be'),
'dongho2': VC([be('giua', 'gap', 'nghi', cam='dongho')], b(.5, 'be'), may='rong'),
'dongho2b': VC([be('giua', 'om', 'ranh', cam='dongho')], gia(.1, 'BÁN: 400 NGHÌN', 1420, 240, 84, '#ffffff'), gia(.5, 'THẬT: 1,5 TRIỆU', 1420, 420, 96), b(.55, 'mat:be', be=dict(expr='soc')), may='be'),
'dongho3': N([be('giua', 'gap', 'vui', cam='dongho')], b(.35, 'be', [('ting',)], be=dict(pose='mung', expr='cuoito', cam='tien')), b(.7, 'mat:be', [('no', 'be')], be=dict(expr='soc')), may='rong'),
'mat': S([be('giua', 'cam', 'ranh', look=(0, -1)), kh('trai', 'dung', 'nghi', turn=.4), na('phai', 'dung', 'buon', turn=-.4)], b(.45, 'mat:be'), b(.72, 'rong', be=dict(pose='chi_len', look=(.6, -1))), may='rong'),
'mat2': P([ba('phai', 'vay', 'cuoito', turn=-.5, mieng='noi'), be('trai', 'dung', 'vui', turn=.5, look=(.5, -1))], b(.45, 'be', be=dict(mieng='noi', pose='vay')), gia(.55, 'NÓN: 35 NGHÌN', 1420, 220, 84), b(.8, 'mat:ban', [('no', 'ban')], ban=dict(expr='soc', mieng=None)), may='ban+be'),
'mat3': L([co('phai', 'chi', 'vui', turn=-.5, mieng='noi', cam='sach'), be('giua', 'dung', 'nghi', turn=.4)], b(.5, 'mat:co'), may='co+be'),
'mat3b': L([be('giua', 'chi_len', 'cuoito', mieng='noi'), co('phai', 'dung', 'soc', turn=-.5)], gia(.15, 'BẢNG: 300 NGHÌN', 620, 220, 76), gia(.45, 'PHẤN: 1 NGHÌN', 1350, 320, 76), gia(.72, 'LỌ HOA: 25 NGHÌN', 960, 180, 76), may='rong'),
'mat4': L([co('phai', 'chi', 'gian', turn=-.6, mieng='noi'), be('bang', 'dung', 'buon'), kh('giua', 'mung', 'cuoito', mieng='cuoi')], b(.45, 'mat:co', [('gian', 'co')]), gia(.7, 'GÓC LỚP: 0 ĐỒNG', 620, 260, 84, '#ffffff'), b(.72, 'rong'), may='rong'),
'dai': K([be('giua', 'chi', 'soc', turn=-.5, cam=None), bo('phai', 'dung', 'nghi', turn=-.4)], gia(.55, 'ĐÀI CŨ: 800 NGHÌN', 620, 300, 90), b(.6, 'mat:be', [('tia', 'be')]), may='rong'),
'dai2': K([bo('phai', 'vay', 'vui', turn=-.5, mieng='noi'), be('giua', 'om', 'cuoito', cam='dai', turn=.4)], b(.5, 'mat:bo'), may='bo+be'),
'dai2b': K([bo('phai', 'cam', 'ranh', tu_x=6.0, di_giay=.7, mieng='noi'), be('giua', 'gap', 'soc', cam='tien', turn=.5)], b(.45, 'mat:bo'), b(.75, 'bo+be', be=dict(pose='giau', cam=None, expr='ranh')), may='bo+be'),
'dai3': N([be('giua', 'om', 'cuoito', cam='lon')], chu(.3, '2,9 TRIỆU', 1450, 260, 150), b(.5, 'mat:be', [('ting',)]), may='be'),
'dai3b': XD([be('tu_trai', 'chi', 'thuong', turn=.6)], chu(.4, 'CÒN 100 NGHÌN!', 960, 180, 120), b(.55, 'be', [('tia', 'be')], be=dict(expr='cuoito', pose='mung')), may='rong'),
# ---------------- Khang phát hiện
'khang': S([kh('giua', 'khoanh', 'ranh'), be('xa', 'cam', 'nghi')], b(.45, 'mat:khang', [('tia', 'khang')]), may='khang'),
'khang2': S([be('giua', 'cam', 'nghi', look=(.3, -1), mieng='noi'), kh('phai', 'dung', 'nghi', turn=-.6)], b(.45, 'mat:be'), b(.72, 'mat:khang', khang=dict(expr='ranh')), may='khang+be'),
'khang3': S([kh('trai', 'chi', 'ranh', turn=.5, cam='but', mieng='noi'), be('phai', 'dung', 'nghi', turn=-.5)], b(.5, 'mat:be', be=dict(expr='vui', mieng='noi')), b(.75, 'khang+be', [('ting',)], khang=dict(expr='soc', mieng=None), be=dict(pose='chi', mieng=None)), may='khang+be'),
'khang4': S([kh('giua', 'om', 'ranh', cam='sach')], b(.3, 'khang', khang=dict(pose='ngon', cam='but', expr='nghi')), chu(.6, 'BIẾT GIÁ!!', 1450, 260, 120, '#ff5232'), b(.66, 'mat:khang', [('va', 'khang')], khang=dict(expr='cuoito', mieng='cuoi')), may='khang'),
# ---------------- bức tranh của Na
'qua': S([na('phai', 'gap', 'thuong', turn=-.5, cam='tranh'), be('giua', 'dung', 'soc', turn=.5)], b(.45, 'mat:na', na=dict(expr='cuoito')), b(.7, 'na+be', be=dict(pose='gap', expr='thuong')), may='na+be'),
'qua2': S([na('phai', 'vay', 'cuoito', turn=-.4, mieng='noi'), be('giua', 'om', 'thuong', cam='tranh', turn=.4)], b(.45, 'mat:be', be=dict(expr='cuoito')), may='na+be'),
'qua3': S([be('giua', 'om', 'nghi', cam='tranh')], gia(.25, '2 NGHÌN', 1400, 260, 130, '#ffffff'), b(.55, 'mat:be', be=dict(expr='buon')), may='be'),
'qua4': S([be('giua', 'vay', 'vui', mieng='noi', turn=.4, cam=None), na('phai', 'dung', 'thuong', turn=-.5)], b(.4, 'be', be=dict(pose='gap', cam='tranh', expr='nghi', mieng=None)), b(.75, 'na+be', be=dict(pose='giau', cam=None), na=dict(expr='buon')), may='na+be'),
# ---------------- bẫy
'cho': S([be('trai', 'vay', 'cuoito', turn=.3), ba('phai', 'vay', 'vui', turn=-.3, cam='banh'), na('xa', 'dung', 'vui'), kh('giua', 'gap', 'ranh', cam='kinh')], chu(.2, 'HỘI CHỢ ĐỒ CŨ', 960, 190, 120), may='rong'),
'cho2': S([be('trai', 'di', 'nghi', tu_x=4.0, di_giay=2.0)], b(.55, 'mat:be', be=dict(look=(1, 0))), b(.8, 'be', be=dict(look=(-1, 0), pose='cam')), may='rong'),
'cho3': S([be('giua', 'cam', 'buon', cam='lon'), meo('phai', 'vui')], b(.45, 'mat:be'), b(.72, 'be', be=dict(pose='om', expr='khoc')), may='be'),
'bay': S([kh('phai', 'ngon', 'cuoito', turn=-.5, tu_x=6.0, di_giay=1.2, mieng='noi', cam='tien'), be('trai', 'dung', 'nghi', turn=.5)], b(.5, 'mat:khang', khang=dict(expr='ranh')), may='rong'),
'bay2': S([be('trai', 'dung', 'so', turn=.5), kh('phai', 'chi', 'ranh', turn=-.5, mieng='noi')], b(.4, 'mat:khang', [('tia', 'khang')]), chu(.72, '100 NGHÌN', 960, 210, 140), b(.72, 'khang+be', be=dict(expr='soc')), may='khang+be'),
'bay3': S([be('giua', 'cam', 'ranh')], chu(.3, 'LÃI x50', 1450, 260, 160, '#7dff8a'), b(.4, 'mat:be', [('ting',)], be=dict(expr='soc')), may='be'),
'bay4': XD([be('tu_trai', 'om', 'cuoito', turn=.6, dong='tho')], chu(.35, 'LENG KENG!', 1400, 220, 130), b(.4, 'be', [('ting',)]), may='rong'),
'bay5': S([be('giua', 'cam', 'nghi', look=(-1, 0))], b(.25, 'be', be=dict(look=(1, 0), turn=.5)), b(.55, 'mat:be', be=dict(look=None, expr='ranh', mieng='noi', turn=0.0)), may='be'),
'ban': S([be('giua', 'gap', 'vui', turn=.5, cam='tranh'), kh('phai', 'gap', 'cuoito', turn=-.5, cam='tien')], b(.45, 'khang+be', [('ting',)], be=dict(cam='tien', expr='cuoito'), khang=dict(cam='tranh', expr='ranh')), chu(.7, '3 TRIỆU!', 960, 200, 150), may='khang+be'),
'ban2': S([kh('giua', 'vay', 'ranh', cam='tranh', mieng='het'), be('trai', 'dung', 'soc', turn=.5, cam='tien')], b(.45, 'mat:khang', [('tia', 'khang')]), chu(.5, '"NA ƠI!"', 1400, 240, 140, '#ffffff'), may='khang'),
'ban2b': S([kh('giua', 'ngon', 'cuoito', cam='tranh', mieng='het'), be('trai', 'hoang', 'so', turn=.5, cam=None)], b(.55, 'mat:be', [('va', 'be')], be=dict(expr='soc')), may='khang+be'),
'ban3': S([na('phai', 'dung', 'soc', turn=-.6), kh('giua', 'quay', 'cuoito', cam='tranh'), be('trai', 'dung', 'so', turn=.6)], b(.35, 'mat:na', [('loe', 'na')]), b(.72, 'na+be', na=dict(expr='buon')), may='rong'),
'ban4': S([na('phai', 'om', 'buon', turn=-.5), be('giua', 'dung', 'buon', turn=.5)], b(.4, 'mat:na', na=dict(mieng='noi')), chu(.45, '"LÃI KHÔNG?"', 620, 240, 110, '#ffffff'), b(.72, 'na+be', na=dict(turn=.9, look=(1, .2), pose='di', tu_x=None, dx=1.6, mieng=None)), may='na+be'),
# ---------------- một mình với ba triệu
'xe': P([be('giua', 'chay', 'cuoito', tu_x=-7.0, di_giay=1.6, kieu='chay')], b(.6, 'be', be=dict(pose='vay', expr='vui')), may='rong'),
'xe2': XD([chu_('tu_phai', 'lau', 'cuoito', turn=-.6), be('tu_trai', 'om', 'vui', turn=.5, cam='tien')], b(.5, 'mc+be', mc=dict(expr='vui', pose='vay')), may='rong'),
'xe3': XD([be('tu_trai', 'om', 'nghi', turn=.6, cam='tien')], gia(.2, '3 TRIỆU', 1450, 200, 150, '#ffffff'), b(.5, 'be'), may='rong'),
'xe3b': XD([be('tu_trai', 'om', 'buon', turn=.3, cam='tien')], b(.3, 'mat:be'), may='be'),
'xe4': P([be('giua', 'di', 'buon', tu_x=-5.0, di_giay=3.0)], b(.55, 'be', be=dict(expr='khoc', pose='om')), may='rong'),
'toi': B([me('phai', 'gap', 'vui', turn=-.4, cam='bat'), be('trai', 'ngoi', 'buon', turn=.3)], chu(.55, 'DƯA MUỐI', 1400, 230, 100, '#ffffff'), b(.6, 'me+be'), may='rong'),
'toi2': B([be('trai', 'chi', 'buon', turn=.5, mieng='noi'), me('phai', 'dung', 'vui', turn=-.5)], b(.45, 'mat:me', me=dict(expr='soc')), b(.75, 'me+be', me=dict(expr='cuoito', mieng='noi'), be=dict(mieng=None)), may='be+me'),
'toi3': B([be('trai', 'om', 'buon', turn=.5), me('phai', 'khoanh', 'nghi', turn=-.5)], b(.35, 'mat:me', me=dict(mieng='noi')), b(.75, 'mat:be', be=dict(expr='soc')), may='me+be'),
'toi4': B([be('trai', 'hoang', 'gian', turn=.4, mieng='het'), me('phai', 'dung', 'thuong', turn=-.5)], b(.45, 'me+be', [('boing',)], me=dict(pose='chi', mieng='noi', expr='cuoito'), be=dict(mieng=None, expr='soc', pose='dung')), may='be'),
'toi5': B([be('giua', 'cam', 'nghi', dong='tho')], b(.35, 'mat:be', be=dict(look=(0, -1))), b(.7, 'be', be=dict(expr='thuong', look=None)), may='be'),
'toi6': B([be('giua', 'om', 'thuong'), me('phai', 'gap', 'thuong', turn=-.4, cam='bat')], b(.35, 'mat:me', me=dict(expr='cuoito')), b(.65, 'mat:be', be=dict(expr='khoc')), may='rong'),
'toi7': B([be('giua', 'cam', 'buon')], gia(.3, '2 NGHÌN', 1400, 260, 120, '#ff6a50'), b(.5, 'mat:be', [('va', 'be')], be=dict(expr='soc')), b(.8, 'be', be=dict(expr='khoc', pose='om')), may='be'),
# ---------------- chuộc lại
'lai': S([be('giua', 'om', 'gian', cam='tien'), kh('trai', 'khoanh', 'ranh', turn=.5), na('xa', 'khoanh', 'buon', **NA_LUNG)], b(.45, 'mat:be'), b(.72, 'rong'), may='rong'),
'lai2': S([kh('giua', 'nhay', 'ranh', cam='tranh'), be('phai', 'om', 'nghi', cam='tien', turn=-.5)], b(.4, 'mat:khang', khang=dict(expr='cuoito')), chu(.6, '3 TRIỆU', 960, 200, 150), may='khang+be'),
'lai3': S([kh('trai', 'ngon', 'ranh', turn=.5, mieng='noi', cam='tranh'), be('phai', 'om', 'so', turn=-.5, cam='tien')], b(.5, 'mat:khang'), b(.75, 'mat:be', be=dict(expr='gian')), may='khang+be'),
'lai4': S([be('giua', 'cam', 'nghi', look=(-.6, -1)), kh('trai', 'nhay', 'cuoito', cam='tranh', turn=.3)], gia(.3, '2 NGHÌN', 520, 190, 110, '#ffffff'), gia(.65, '. . .', 520, 190, 110, '#ffffff'), b(.7, 'mat:be', be=dict(expr='soc')), may='rong'),
'lai5': S([na('giua', 'khoanh', 'buon', **NA_LUNG), be('trai', 'om', 'buon', turn=.6, cam='tien')], b(.45, 'mat:be'), may='na+be'),
'lai5b': S([na('phai', 'om', 'buon', cam='soi', **NA_LUNG), be('giua', 'cam', 'thuong', turn=.4)], b(.3, 'mat:na'), b(.65, 'mat:be', be=dict(expr='khoc')), may='na+be'),
'lai6': S([be('giua', 'gap', 'gian', turn=-.5, cam='tien'), kh('trai', 'gap', 'soc', turn=.5)], b(.45, 'khang+be', khang=dict(cam='tien', expr='cuoito'), be=dict(cam=None, expr='buon', pose='giau')), b(.75, 'xa'), may='khang+be'),
'lai7': N([be('giua', 'om', 'buon', cam='lon')], chu(.3, '0 ĐỒNG', 1450, 280, 160, '#ff5232'), b(.5, 'mat:be', be=dict(expr='khoc')), may='be'),
'lai8': S([be('giua', 'om', 'thuong', cam='tranh')], b(.35, 'mat:be', [('ting',)]), b(.7, 'be', be=dict(look=(.2, -.9))), may='be'),
'lai9': S([be('giua', 'om', 'gian', cam='tranh', mieng='noi', tu_x=-4.0, di_giay=1.0), na('phai', 'khoanh', 'buon', **NA_LUNG)], b(.45, 'mat:be'), b(.75, 'na+be', be=dict(mieng='het')), may='rong'),
'lai10': S([na('phai', 'khoanh', 'nghi', mieng='noi', **NA_LUNG), be('giua', 'om', 'so', cam='tranh', turn=.5)], b(.35, 'mat:na'), b(.72, 'mat:be', [('va', 'be')], be=dict(expr='gian', mieng='het'), na=dict(mieng=None)), may='na+be'),
'lai11': S([na('phai', 'khoanh', 'buon', turn=.2), be('giua', 'om', 'nghi', cam='tranh', turn=.5)], b(.45, 'mat:na', [('boing',)], na=dict(expr='cuoikhoc', turn=-.5, mieng='noi')), b(.75, 'na+be', be=dict(expr='soc')), may='na+be'),
'lai12': S([na('phai', 'gap', 'thuong', turn=-.5, cam='soi', mieng='noi'), be('giua', 'gap', 'soc', turn=.5, cam='tranh')], b(.5, 'mat:na', na=dict(expr='cuoito')), chu(.72, '"CẤM BÁN!"', 960, 200, 130), b(.75, 'na+be', be=dict(expr='thuong', cam='soi'), na=dict(cam=None, mieng=None)), may='na+be'),
'lai13': S([be('giua', 'om', 'thuong', cam='soi'), na('phai', 'dung', 'thuong', turn=-.5)], gia(.15, '0 ĐỒNG', 960, 190, 100, '#ffffff'), b(.45, 'mat:be', [('ting',)], be=dict(expr='cuoito')), b(.75, 'na+be'), may='be'),
'khang5': S([kh('giua', 'om', 'buon', cam='tien'), be('xa', 'vay', 'cuoito'), na('xa', 'dung', 'vui', ten='na2', dx=-1.4)], b(.5, 'mat:khang'), may='rong'),
'khang6': S([kh('trai', 'dung', 'buon', turn=.5, mieng='noi', cam='tien'), be('phai', 'cam', 'nghi', turn=-.5, look=(-.6, -.9))], b(.45, 'mat:khang', khang=dict(expr='nghi')), b(.75, 'khang+be', khang=dict(mieng=None)), may='khang+be'),
'khang7': S([be('phai', 'chi', 'thuong', turn=-.5, mieng='noi'), kh('trai', 'om', 'soc', turn=.5)], b(.35, 'mat:khang'), b(.65, 'mat:khang', khang=dict(expr='khoc')), may='khang+be'),
'khang8': S([kh('giua', 'lau', 'khoc', cam='kinh')], b(.35, 'mat:khang', khang=dict(expr='nghi')), b(.6, 'rong', khang=dict(pose='di', dx=-5.0, expr='buon', turn=-.8)), may='khang'),
# ---------------- nhẹ lại
'sau': P([be('giua', 'cam', 'nghi', look=(0, -1))], gia(.15, '15 NGHÌN', 620, 260, 80, '#ffffff'), gia(.45, '4 0 . . .', 1350, 360, 70, '#cfd8e8'), b(.55, 'mat:be', be=dict(expr='vui')), may='rong'),
'sau2': XD([be('tu_trai', 'om', 'thuong', turn=.7)], b(.5, 'be', be=dict(expr='buon')), may='rong'),
'sau3': S([na('giua', 'di', 'cuoito', tu_x=-3.0, di_giay=3.0), be('trai', 'chay', 'cuoito', tu_x=-7.0, di_giay=2.0, kieu='chay')], b(.55, 'na+be', be=dict(pose='di', mieng='cuoi')), may='rong'),
'sau4': XD([chu_('tu_phai', 'cam', 'buon', turn=-.6, cam=None), be('tu_trai', 'vay', 'cuoito', turn=.4, dx=-.6)], b(.5, 'mat:mc'), may='rong'),
# ---------------- cú lật
'lat': N([be('can', 'dung', 'nghi', look=(0, -1))], b(.45, 'mat:be'), may='be', goc='rong'),
'lat2': N([be('giua', 'di', 'nghi', tu_x=-5.0, di_giay=1.4, cam='bat')], b(.55, 'be', be=dict(pose='cam')), may='rong'),
'lat2b': N([be('giua', 'dung', 'soc', look=(0, -1))], b(.4, 'mat:be', [('loe', 'be')]), may='be'),
'lat3': N([be('giua', 'chi_len', 'nghi', look=(0, -1))], chu(.45, '[ NHÃN DÁN ]', 960, 170, 110, '#fff4d0', 2.0), b(.55, 'mat:be'), may='be'),
'lat4': N([be('giua', 'cam', 'soc', look=(0, -1))], b(.45, 'mat:be', be=dict(expr='thuong')), may='be'),
'lat5': N([be('giua', 'om', 'khoc', look=(0, -1))], chu(.02, 'KHÔNG BÁN', 960, 180, 210, '#ffffff', 3.0), b(.3, 'xa', [('loe',)]), may='be'),
'lat6': N([be('giua', 'om', 'soc')], b(.45, 'mat:be', be=dict(expr='thuong')), may='be'),
'lat6b': N([be('giua', 'om', 'khoc')], chu(.1, 'KHÔNG BÁN', 960, 200, 130, '#e6d08a', 2.2), b(.5, 'mat:be'), may='be'),
'lat7': N([be('giua', 'gap', 'nghi', cam='sach')], b(.45, 'be', be=dict(expr='thuong')), may='rong'),
'lat7b': N([be('giua', 'om', 'cuoito', cam='tranh')], b(.45, 'mat:be', be=dict(expr='soc')), may='be'),
'lat8': N([be('giua', 'om', 'thuong', cam='sach')], chu(.25, 'KHÔNG BÁN', 960, 200, 130, '#e6d08a', 2.4), b(.45, 'mat:be', be=dict(expr='khoc')), may='be'),
'lat9': B([me('phai', 'gap', 'vui', turn=.7, cam='bat'), be('giua', 'gap', 'ranh', turn=.5, cam='but', tu_x=-5.0, di_giay=1.4)], b(.5, 'me+be', be=dict(cam='giay')), b(.8, 'mat:be', be=dict(expr='cuoito')), may='rong'),
'lat10': P([me('giua', 'di', 'cuoito', tu_x=-6.0, di_giay=3.0, cam='rau'), ba('phai', 'dung', 'nghi', turn=-.5)], chu(.3, 'KHÔNG BÁN', 960, 240, 90, '#fff4d0', 2.0), b(.6, 'me', me=dict(expr='vui')), may='rong'),
'lat11': P([ba('phai', 'chi', 'nghi', turn=-.5, mieng='noi', cam='rau'), me('giua', 'dung', 'vui', turn=.4)], b(.4, 'mat:ban'), b(.7, 'ban+me', me=dict(expr='soc')), may='ban+me'),
'lat11b': P([me('giua', 'lau', 'soc', turn=-.6)], b(.3, 'mat:me', me=dict(expr='thuong', turn=0.0, pose='om')), b(.7, 'me', me=dict(expr='cuoikhoc')), may='me'),
'het': N([be('giua', 'om', 'thuong', cam='lon')], b(.5, 'mat:be', be=dict(expr='vui')), may='rong'),
'hetb': N([be('giua', 'om', 'cuoito', cam='soi', mieng='cuoi')], b(.3, 'mat:be', [('ting',)]), chu(.4, 'BẠN CÓ GIÁ KHÔNG?', 960, 180, 110, '#ffffff', 3.0), b(.65, 'xa'), may='be'),
}
