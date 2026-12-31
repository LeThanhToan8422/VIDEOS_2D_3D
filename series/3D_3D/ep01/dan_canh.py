"""Dàn cảnh tập 1 (nhân vật 2D trên nền 3D): mỗi mã câu trong lines.py một cảnh cho dung.py."""
import math
from dung import n, b, cau

NGUOC = math.pi-.55
TAY = dict(neo=(31, -45), rot=NGUOC)


def be(cho='giua', dang='dung', mat='vui', **kw): return n('be', cho, dang, mat, **kw)
def me(cho='phai', dang='dung', mat='vui', **kw): return n('me', cho, dang, mat, **kw)
def bo(cho='trai', dang='dung', mat='vui', **kw): return n('bo', cho, dang, mat, **kw)
def kh(cho='trai', dang='dung', mat='ranh', **kw): return n('khang', cho, dang, mat, **kw)
def na(cho='phai', dang='dung', mat='vui', **kw): return n('na', cho, dang, mat, **kw)
def co(cho='phai', dang='dung', mat='vui', **kw): return n('co', cho, dang, mat, **kw)
def th(cho='phai', dang='dung', mat='vui', **kw): return n('thay', cho, dang, mat, **kw)
def meo(cho='phai', mat='vui', **kw): return n('meo', cho, 'dung', mat, **kw)
def treo(mat='so', **kw): return n('be', 'cot', 'bam', mat, **dict(TAY, dong='lac', **kw))


def chu(u, s, x=1500, y=330, co_=150, mau='#ffe21f', lau=1.2): return b(u, fx=[('chu', s, x, y, co_, mau, lau)])


# bộ cảnh
def P(ai, *nh, **kw): return cau('pho', ai, *nh, **kw)
def B(ai, *nh, **kw): return cau('bep', ai, *nh, **kw)
def N(ai, *nh, **kw): return cau('phong_ngu', ai, *nh, **kw)
def K(ai, *nh, **kw): return cau('phong_khach', ai, *nh, **kw)
def L(ai, *nh, **kw): return cau('lop', ai, *nh, **kw)
def S(ai, *nh, **kw): return cau('san_truong', ai, *nh, **kw)
def V(ai, *nh, **kw): return cau('san_van_dong', ai, *nh, **kw)
def T(ai, *nh, **kw): return cau('tiem', ai, *nh, **kw)


def lop_hoc(mat='nghi', **kw):
    """ba bạn ngồi hàng đầu (chỉ thấy nửa trên), mắt ngước theo"""
    return [n(ai, [x, y, z], 'ngoi', mat, ten=f'hs{i}', h=h, look=(lx, -.9), **kw)
            for i, (ai, x, y, z, h, lx) in enumerate((('ban', -2.5, -1.7, -.15, 1.7, .7), ('khang', -1.6, -2.1, -.3, 1.65, .5), ('na', 2.45, -1.8, -.15, 1.65, -.7)))]


ME_DEP = dict(turn=-.5, look=(-.8, -.75), cam='dep')
CANH = {
# ---------------- mở đầu
'den': P([treo('so', mieng='meu'), me('phai', 'dep', 'gian', tu_x=6.0, di_giay=.6, kieu='chay', **ME_DEP)],
         b(.25, 'mat:be', be=dict(expr='khoc')), b(.62, 'rong', [('no', 'be')], be=dict(expr='soc', mieng='het')), may='be'),
'den2': P([treo('so'), me('phai', 'chongnanh', 'gian', dong='tho', **ME_DEP)],
          b(.2, 'me', [('gian', 'me')], me=dict(pose='dep', mieng='het')), b(.45, 'me+be', me=dict(pose='ngon', expr='ranh', mieng='noi')),
          b(.66, 'mat:me', [('tia', 'me')], me=dict(pose='nhay', expr='gian', mieng='het', dong='nhay')), b(.84, 'me+be', be=dict(expr='soc', pose='tuot')), may='me+be'),
'den3': P([treo('khoc'), kh('trai', 'quay', 'ranh', turn=.45, cam='may')],
          b(.16, 'khang', khang=dict(expr='cuoito', mieng='cuoi', dong='cuoi')), b(.46, 'be', be=dict(mieng='meu')), b(.62, 'mat:khang', khang=dict(expr='cuoikhoc')),
          chu(.2, 'HA HA', 1500, 300, 130, '#ffffff', .8), chu(.66, 'HA HA', 360, 340, 130, '#ffffff', .8), may='khang'),
'den4': P([treo('so')], b(.22, 'mat:be', [('loe', 'be'), ('va', 'be')], be=dict(expr='soc')), chu(.22, '3 KG', 1550, 640, 200, '#ffe21f', 1.3),
          b(.55, 'be', be=dict(expr='khoc', pose='tuot', mieng='meu')), may='be', gio=.52),
'quaylai': P([treo('buon')], b(.35, 'xa'), b(.62, 'rong', [('loe',)]), may='be'),
# ---------------- trước đó
'truoc': N([be('can', 'chongnanh', 'vui', mieng='cuoi')], b(.45, 'mat:be', be=dict(pose='khoanh', expr='ranh')), b(.75, 'rong', be=dict(pose='dung', expr='vui'))),
'truoc2': T([be('tu_trai', 'om', 'thuong', turn=.6, dong='tho')], b(.35, 'be', be=dict(expr='soc')), b(.66, 'rong', be=dict(pose='chi', expr='thuong')), goc='tu', may='rong'),
'gia': T([be('tu_trai', 'chi', 'soc', turn=.5)], b(.3, 'rong', be=dict(pose='dung', expr='buon', cam='lon')), b(.66, 'be', be=dict(expr='khoc')), goc='tu', may='rong'),
'gia2': N([be('giua', 'om', 'nghi', cam='lon')], b(.4, 'mat:be', be=dict(expr='buon')), b(.7, 'be', be=dict(pose='vay_xuong', expr='khoc', dong='run'))),
'khang': S([kh('giua', 'quay', 'ranh', cam='choi', dong='tho'), be('phai', 'dung', 'thuong', turn=-.6)],
           b(.3, 'khang', khang=dict(pose='chi_len', expr='cuoito', mieng='cuoi')), b(.68, 'khang+be', be=dict(expr='buon'))),
'khang2': S([kh('giua', 'ngon', 'ranh', cam='choi', mieng='noi', turn=.4), be('phai', 'dung', 'buon', turn=-.5)],
            b(.4, 'mat:khang', khang=dict(expr='cuoito')), b(.72, 'be', be=dict(expr='gian', pose='chongnanh'))),
'na': S([be('giua', 'dung', 'buon', turn=.3), na('phai', 'vay', 'vui', turn=-.4, tu_x=6.0, di_giay=1.0)],
        b(.45, 'na+be', na=dict(pose='dung', expr='thuong', mieng='noi')), b(.75, 'mat:na', na=dict(expr='cuoito'))),
'bua': B([be('trai', 'gap', 'vui', turn=.5), me('phai', 'gap', 'thuong', turn=-.5, cam='thit')],
         b(.3, 'me+be', me=dict(pose='chi', cam='thit')), b(.55, 'mat:be', be=dict(expr='cuoito', mieng='cuoi')), b(.75, 'me', me=dict(pose='dung', cam=None, expr='thuong', mieng='noi'))),
'bua2': B([be('trai', 'cam', 'vui', turn=.4), me('phai', 'dung', 'vui', turn=-.3, dong='tho')],
          b(.2, 'me', [('boing', 'me')], me=dict(pose='om', expr='nghi')), chu(.4, 'LẠCH CẠCH', 1450, 320, 110, '#ffffff', 1.0), b(.7, 'be', be=dict(expr='cuoito'))),
# ---------------- nói dối đầu tiên
'hoc': N([be('trai', 'ngoi', 'vui', cam='choi', turn=.4), me('phai', 'chongnanh', 'nghi', turn=-.5)],
         b(.45, 'mat:me', me=dict(pose='ngon', expr='nghi', mieng='noi'))),
'hoc2': N([be('trai', 'ngoi', 'ranh', cam='choi', dong='tho'), me('phai', 'chongnanh', 'nghi', turn=-.5)],
          b(.45, 'mat:be', be=dict(expr='ranh', mieng='noi')), b(.8, 'me+be', me=dict(expr='vui'))),
'hoc3': N([be('giua', 'cam', 'ranh', cam=None)], b(.55, 'mat:be', be=dict(expr='cuoito', mieng='cuoi')), b(.8, 'be', be=dict(pose='khoanh', expr='ranh'))),
'can': N([be('can', 'dung', 'nghi')], b(.35, 'be', be=dict(expr='nghi', pose='cam')), b(.55, 'mat:be', [('loe', 'be'), ('no', 'be')], be=dict(expr='soc'))),
'mung': N([be('can', 'mung', 'cuoito', mieng='het', dong='nhay')], b(.35, 'mat:be', be=dict(expr='cuoito')), b(.62, 'rong', [('tia', 'be')], be=dict(pose='chi_len', mieng='noi'))),
'rang': N([be('giua', 'khoanh', 'ranh', turn=.4), me('phai', 'chongnanh', 'nghi', turn=-.5, mieng='noi', tu_x=6.0)],
          b(.5, 'mat:be', be=dict(expr='cuoito', mieng='noi'), me=dict(mieng=None))),
'rang2': N([be('can', 'dung', 'soc')], b(.2, 'mat:be', [('ting', 'be')]), may='be'),
'rang3': B([be('trai', 'gap', 'ranh', turn=.5, cam='rau', dz=.3), me('phai', 'dung', 'thuong', turn=-.5)],
           b(.3, 'mat:be', be=dict(expr='cuoito', mieng='noi')), b(.62, 'me+be', [('ting',)], be=dict(pose='chi', mieng='noi', dong='bay', dz=.3), me=dict(expr='cuoito'))),
'lop': L([co('phai', 'chongnanh', 'nghi', turn=-.5, mieng='noi'), be('giua', 'dung', 'so', turn=.4)],
         b(.4, 'mat:be', be=dict(expr='ranh', mieng='noi', pose='giau'), co=dict(mieng=None)), b(.75, 'co+be', co=dict(expr='nghi', pose='cam'))),
'lop2': L([co('phai', 'cam', 'nghi', turn=-.5), be('giua', 'mung', 'soc', dong='nhay')],
          b(.3, 'be', [('boing', 'be')], be=dict(expr='cuoito')), chu(.35, 'TƯNG!', 1450, 300, 130, '#ffffff', .8), b(.65, 'mat:be', be=dict(expr='cuoito', mieng='cuoi'))),
'hieu': N([be('giua', 'cam', 'nghi', dong='tho')], b(.3, 'mat:be', [('no', 'be')], be=dict(expr='soc')), b(.6, 'be', be=dict(pose='ngon', expr='ranh', dong='bay', dz=.35))),
'hieu2': N([be('giua', 'khoanh', 'nghi', dong='bay', dz=.35)], b(.4, 'mat:be', be=dict(expr='nghi')), b(.72, 'be', be=dict(pose='chongnanh', expr='ranh'))),
# ---------------- thử nghiệm
'thu': N([be('can', 'chongnanh', 'ranh', cam=None)], b(.35, 'mat:be', be=dict(expr='nghi')), b(.62, 'be', be=dict(pose='ngon', expr='ranh', cam='but'))),
'thu2': N([be('can', 'chi_len', 'cuoito', mieng='het')], b(.45, 'mat:be', be=dict(expr='cuoito')), b(.68, 'rong', [('ting',)], be=dict(pose='mung', dong='bay', dz=.4))),
'thu3': N([be('can', 'khoanh', 'ranh', mieng='noi', dong='bay', dz=.4)], b(.5, 'mat:be', [('ting',), ('no', 'be')], be=dict(expr='soc', mieng=None)), may='be'),
'thu4': N([be('can', 'cam', 'nghi', dong='bay', dz=.5)], b(.35, 'mat:be', be=dict(expr='soc')), b(.7, 'rong', [('ting',)], be=dict(pose='mung', expr='cuoito'))),
'thu5': N([be('giua', 'mung', 'cuoito', dong='len', toc=2.2)], b(.55, 'mat:be', [('va', 'be'), ('loe', 'be')], be=dict(expr='khoc', pose='lau')), may='rong'),
'thu6': N([be('giua', 'bam', 'so', dong='bay', dz=2.0)], b(.3, 'be', be=dict(expr='so', look=(0, 1))), b(.55, 'mat:be', be=dict(expr='cuoito', mieng='noi', pose='vay')), b(.82, 'rong', [('ting',)], be=dict(mieng=None))),
'tin': S([be('giua', 'dung', 'soc', turn=.5), na('phai', 'chi', 'vui', turn=-.4, cam='thu')], b(.5, 'mat:be', be=dict(expr='soc'))),
'tin2': S([be('giua', 'om', 'soc', cam='thu', dong='tho')], b(.35, 'mat:be', be=dict(expr='thuong')), b(.6, 'be', [('no', 'be')], be=dict(pose='mung', expr='cuoito', dong='nhay', cam=None)),
          chu(.62, '5 TRIỆU', 1480, 300, 170)),
'tin3': T([be('tu_trai', 'chi', 'thuong', turn=.5, dong='tho')], b(.45, 'be', [('tia', 'be')], be=dict(expr='ranh')), goc='tu', may='rong'),
# ---------------- lợi dụng
'nhay': S([th('phai', 'dung', 'vui', turn=-.5), be('giua', 'om_bung', 'khoc', mieng='meu')],
          b(.3, 'mat:be', be=dict(expr='ranh')), b(.48, 'rong', [('tia', 'be'), ('boing',)], be=dict(pose='mung', expr='cuoito', dong='len', toc=1.3, mieng='cuoi'), thay=dict(expr='soc', pose='hoang'))),
'thay': S([th('phai', 'hoang', 'soc', turn=-.5, mieng='het'), be('giua', 'chongnanh', 'ranh', turn=.4)],
          b(.45, 'mat:thay', [('no', 'thay')]), b(.68, 'be', be=dict(pose='ngon', mieng='noi', expr='cuoito'), thay=dict(mieng=None))),
'thay2': S([th('phai', 'chi', 'cuoito', turn=-.5, cam='giay'), be('giua', 'mung', 'cuoito', dong='bay', dz=.5)], b(.45, 'thay', thay=dict(pose='dung', cam='but', mieng='noi')), b(.72, 'thay+be')),
'doi': S([kh('trai', 'khoanh', 'ranh', turn=.5), be('phai', 'chongnanh', 'ranh', turn=-.5, dong='bay', dz=.3)],
         b(.4, 'mat:khang', [('no', 'khang')], khang=dict(expr='soc')), b(.7, 'khang+be', [('va',)], khang=dict(expr='gian', pose='vay_xuong', dong='run'))),
'doi2': S([kh('trai', 'chi', 'nghi', turn=.6, mieng='noi'), be('phai', 'khoanh', 'ranh', turn=-.5, dong='bay', dz=.4)],
          b(.45, 'be', be=dict(pose='ngon', mieng='noi', expr='cuoito'), khang=dict(mieng=None)), b(.8, 'khang+be', [('ting',)], khang=dict(expr='nghi', pose='cam'))),
'doi3': S([kh('giua', 'ngoi', 'khoc', cam='rau', mieng='noi', dong='run')], b(.4, 'mat:khang', khang=dict(expr='buon')), b(.72, 'rong', khang=dict(expr='gian'))),
'tap': N([be('giua', 'cam', 'nghi', dong='bay', dz=.6)], b(.35, 'mat:be', be=dict(expr='ranh')), b(.68, 'be', [('tia', 'be')], be=dict(pose='ngon', expr='cuoito', mieng='noi'))),
'tap2': N([be('giua', 'ngon', 'ranh', cam='giay', dong='bay', dz=.3)], b(.5, 'mat:be', be=dict(expr='cuoito')), may='be'),
'tap3': N([bo('trai', 'vay_xuong', 'vui', mieng='cuoi', turn=.4), be('phai', 'chi', 'cuoito', mieng='noi', turn=-.5, dong='bay', dz=.3)],
          chu(.15, '6:00', 1550, 260, 160, '#ffffff', 1.0), b(.55, 'bo', bo=dict(pose='chongnanh', expr='cuoito'))),
'tap4': S([th('phai', 'dung', 'soc', turn=-.5), be('giua', 'chi', 'cuoito', mieng='noi', turn=.5, dong='bay', dz=.4)],
          chu(.12, '7:00', 1550, 260, 160, '#ffffff', 1.0), b(.55, 'mat:thay', thay=dict(expr='cuoito', mieng='cuoi'))),
'tap5': L([co('phai', 'dung', 'soc', turn=-.5), be('giua', 'mung', 'cuoito', mieng='noi', turn=.4, dong='bay', dz=.5)],
          chu(.12, '9:00', 1550, 260, 160, '#ffffff', 1.0), b(.55, 'mat:co', co=dict(expr='cuoito', mieng='cuoi'))),
'tap6': L([co('phai', 'chi', 'cuoito', cam='giay', turn=-.5), be('giua', 'dung', 'soc', dong='bay', dz=.9)],
          b(.3, 'be'), b(.62, 'co+be', [('ting',)], be=dict(expr='khoc'), co=dict(mieng='noi'))),
'ro': V([be('giua', 'mung', 'cuoito', dong='xoay', dz=.5)], b(.45, 'mat:be', be=dict(expr='cuoito', mieng='cuoi', dong='bay')), may='rong'),
'ro2': V([be('giua', 'gap', 'vui', cam='banh', mieng='noi', dong='bay', dz=.9)], b(.45, 'be', be=dict(expr='cuoito')), b(.75, 'mat:be'), may='rong'),
'san': V([be('trai', 'mung', 'cuoito', dong='len', toc=.7, dz=.4), n('ban', 'phai', 'dung', 'soc', turn=-.4)],
         b(.35, 'rong', be=dict(cho='giua', expr='cuoito')), b(.66, 'mat:ban', [('va', 'ban')], ban=dict(pose='hoang', expr='soc', mieng='het')), chu(.7, 'BỊCH!', 1500, 300, 160)),
'san2': V([th('phai', 'cam', 'nghi', turn=-.5), kh('trai', 'chi', 'gian', turn=.5, mieng='het')],
          b(.55, 'thay', thay=dict(pose='om', expr='soc'), khang=dict(mieng=None)), b(.8, 'mat:thay', [('no', 'thay')])),
'fan': S([be('giua', 'chongnanh', 'ranh', dong='bay', dz=.6), na('trai', 'mung', 'cuoito', dong='nhay', turn=.5), kh('phai', 'khoanh', 'gian', turn=-.5)],
         chu(.3, 'CHỮ KÝ!', 1500, 250, 120, '#ffffff'), b(.55, 'mat:be', be=dict(expr='cuoito', pose='chi_len', cam='giay'))),
'fan2': S([na('trai', 'chi', 'nghi', turn=.6, mieng='noi'), be('giua', 'khoanh', 'ranh', dong='bay', dz=.6)],
          b(.45, 'mat:be', be=dict(expr='cuoito', mieng='noi'), na=dict(mieng=None)), b(.78, 'na+be', [('ting',)], be=dict(dz=1.0))),
'fan4': S([n('mc', 'phai', 'chi', 'cuoito', cam='mic', turn=-.5, mieng='noi'), be('giua', 'mung', 'cuoito', dong='bay', dz=.7)],
          b(.35, 'be', be=dict(pose='ngon', mieng='noi')), b(.66, 'rong', [('ting',), ('tia', 'be')], be=dict(pose='bam', expr='soc', dz=2.2))),
'fan3': S([na('phai', 'vay', 'vui', turn=-.5), be('giua', 'khoanh', 'ranh', turn=.3, dong='bay', dz=.8)],
          b(.4, 'be', be=dict(pose='ngon', mieng='noi', turn=-.5)), b(.7, 'mat:na', na=dict(pose='dung', expr='buon'))),
'na2': S([na('phai', 'dung', 'buon', turn=-.5, mieng='noi'), be('giua', 'chongnanh', 'cuoito', turn=.4, dong='bay', dz=.9)],
         b(.3, 'na', be=dict(mieng='noi'), na=dict(mieng=None, expr='nghi', look=(-.6, .9))), b(.55, 'rong', be=dict(pose='vay', expr='cuoito'), na=dict(pose='cam')), b(.82, 'mat:na', na=dict(expr='buon', look=None))),
'na3': N([na('giua', 'dung', 'buon', turn=.5, tu_x=-6.0, di_giay=.9)],
         b(.34, 'mat:na', na=dict(pose='cam', expr='nghi', tu_x=None)), b(.55, 'rong', na=dict(pose='ngoi', cam='giay', expr='nghi')),
         b(.78, 'na', [('boing',)], na=dict(pose='om', cam='but', expr='thuong'))),
# ---------------- rắc rối
'quat': L([*lop_hoc('nghi'), be('giua', 'cam', 'nghi', dong='tho')], b(.24, 'xa', be=dict(look=(-.8, -.9), pose='chi_len')), b(.42, 'mat:be', be=dict(expr='nghi', mieng='het', look=None)), b(.55, 'rong', [('va', 'be'), ('loe', 'be')], be=dict(pose='hoang', expr='soc', dong='len', toc=1.0, mieng='het')),
          chu(.56, 'HẮT XÌ!', 1500, 620, 140), b(.82, 'be')),
'quat2': L([*lop_hoc('soc'), be('phai', 'hoang', 'khoc', dong='xoay', dz=2.15, h=2.0, ban_kinh=.75), co('phai', 'dung', 'soc', turn=-.3, look=(-.5, -.9), cam='sach')],
           b(.18, 'mat:khang', khang=dict(expr='soc', mieng='het')), b(.35, 'rong', be=dict(pose='chay', mieng='het'), co=dict(pose='chi_len', expr='soc')), b(.54, 'mat:co'), b(.7, 'xa', be=dict(pose='hoang'), co=dict(pose='hoang', expr='gian', mieng='het')), may='rong'),
'quat3': L([*lop_hoc('cuoito'), co('phai', 'ngon', 'ranh', turn=-.3, mieng=None, cam='sach'), be('giua', 'bam', 'so', dong='bay', dz=1.3)],
           b(.3, 'mat:co', co=dict(mieng='noi')), b(.72, 'co+be', be=dict(expr='khoc', cam='but'))),
'gio': S([be('giua', 'dung', 'so', dong='bay', dz=.5)], b(.5, 'mat:be', [('no', 'be')], be=dict(expr='soc')), gio=.1),
'gio2': P([be('giua', 'hoang', 'soc', mieng='het', dong='xoay', dz=1.0)], b(.4, 'xa'), b(.7, 'rong', be=dict(expr='khoc')), gio=0.0),
'gio3': P([n('ban', 'phai', 'chongnanh', 'vui', turn=-.5, mieng='noi', cam='bat'), be('giua', 'hoang', 'khoc', dong='bay', dz=.8)],
          b(.4, 'mat:ban', ban=dict(expr='vui')), b(.72, 'ban+be', be=dict(expr='soc'), ban=dict(mieng=None, expr='nghi'))),
'tam': N([be('giua', 'hoang', 'gian', dong='bay', dz=1.0)], b(.45, 'mat:be', be=dict(expr='khoc', mieng='meu')), b(.75, 'be', be=dict(pose='khoanh'))),
'ngu': N([be('giua', 'dung', 'cuoito', dong='bay', dz=2.4, rot=1.5)], b(.45, 'be', [('va', 'be')], be=dict(expr='soc', pose='hoang')), b(.72, 'mat:be', be=dict(expr='khoc'))),
'da': N([be('giua', 'om', 'nghi', cam='da', dong='bay', dz=.9)], b(.35, 'mat:be', be=dict(expr='ranh')), b(.62, 'rong', [('va', 'be')], be=dict(dz=0.0, dong='run', expr='khoc', pose='om_bung', cam=None))),
'da2': B([me('phai', 'chongnanh', 'nghi', turn=-.5, mieng='noi'), be('giua', 'om_bung', 'so', turn=.4, dong='run')],
         b(.35, 'mat:be', be=dict(expr='ranh', mieng='noi'), me=dict(mieng=None)), b(.68, 'me+be', [('va', 'be')], be=dict(expr='khoc', cam='da', pose='om'))),
'meo': S([be('giua', 'om_bung', 'khoc', dong='bay', dz=.3, cam='da'), meo('phai', 'vui', dx=-.4)], b(.4, 'be', be=dict(expr='buon')), b(.75, 'meo+be', [('ting',)])),
'meo2': N([be('giua', 'dung', 'soc', dong='bay', dz=.9), meo('can', 'vui', h=1.5)], b(.35, 'meo', meo=dict(expr='ngu')), b(.65, 'meo+be', [('va', 'meo')], be=dict(expr='khoc'), meo=dict(expr='vui'))),
# ---------------- nói thật
'quyet': N([be('giua', 'chi_len', 'gian', mieng='het', dong='tho')], b(.5, 'mat:be', [('tia', 'be')], be=dict(expr='gian'))),
'canh': B([me('phai', 'gap', 'thuong', turn=-.5, mieng='noi', cam='bat'), be('trai', 'gap', 'nghi', turn=.5, cam='dua')],
          b(.4, 'mat:be', be=dict(expr='nghi'), me=dict(mieng=None)), b(.66, 'me+be', [('ting',)], be=dict(mieng='noi', expr='vui'), me=dict(expr='soc'))),
'canh2': B([bo('trai', 'dung', 'nghi', turn=.5), me('phai', 'chongnanh', 'gian', turn=-.5), be('giua', 'dung', 'so'), meo('trai', 'soc', dx=-1.15, h=1.1)],
           b(.3, 'mat:me', [('gian', 'me')]), b(.55, 'mat:bo', bo=dict(expr='gian')), b(.75, 'meo', [('boing',)]), may='rong'),
'toc': B([bo('trai', 'chongnanh', 'cuoito', turn=.5, mieng='noi'), be('giua', 'cam', 'nghi', turn=-.4)],
         b(.4, 'mat:be', be=dict(mieng='noi', expr='vui'), bo=dict(mieng=None)), b(.68, 'bo+be', [('va', 'bo'), ('no', 'bo')], bo=dict(expr='soc'))),
'phat': B([be('giua', 'om', 'khoc', cam='bat', dong='run'), me('phai', 'chi', 'gian', turn=-.5, mieng='het')], b(.45, 'mat:be', be=dict(expr='buon'), me=dict(mieng=None)), b(.75, 'me+be')),
'phat2': B([bo('trai', 'khoanh', 'gian', turn=-.6), me('phai', 'khoanh', 'gian', turn=.6), be('giua', 'dung', 'buon'), meo('trai', 'ngu', dx=-1.15, h=1.1)],
           b(.5, 'mat:be', be=dict(expr='khoc')), may='rong'),
'ngon': B([be('trai', 'gap', 'buon', turn=.5, cam='dua'), me('phai', 'cam', 'thuong', turn=-.5)],
          b(.35, 'mat:be', be=dict(expr='nghi')), b(.72, 'be', be=dict(expr='cuoito', pose='vay', mieng='noi', cam=None))),
'ngon2': B([be('trai', 'vay', 'cuoito', turn=.5, mieng='noi'), me('phai', 'mung', 'cuoito', turn=-.4)], b(.4, 'mat:be', [('ting',)], be=dict(expr='soc', mieng=None, dong='bay', dz=.5)), may='me+be'),
# ---------------- Khang giăng bẫy
'nghingo': S([kh('phai', 'cam', 'nghi', turn=-.5, tu_x=6.0, di_giay=1.2), be('trai', 'vay', 'cuoito', turn=.3, dong='bay', dz=.4)], b(.55, 'mat:khang', [('tia', 'khang')], khang=dict(expr='ranh'))),
'nghingo2': S([kh('phai', 'cam', 'nghi', turn=-.6), be('giua', 'om_bung', 'so', dong='run', cam='da')],
              b(.3, 'khang', khang=dict(expr='soc')), b(.52, 'be', be=dict(pose='ngon', mieng='noi', expr='cuoito', cam='rau', dong='bay', dz=.6)), b(.82, 'mat:khang', [('no', 'khang')], khang=dict(expr='soc'))),
'nghingo3': S([kh('giua', 'om', 'ranh', cam='sach', dong='tho')], b(.3, 'khang', khang=dict(pose='ngon', cam='but', expr='nghi')), b(.66, 'mat:khang', [('tia', 'khang'), ('va', 'khang')], khang=dict(expr='cuoito', mieng='cuoi')),
              chu(.7, 'NÓI DỐI = BAY', 960, 230, 130, '#ff5236', 1.4)),
'bay': S([kh('phai', 'dung', 'thuong', turn=-.6, tu_x=6.0, kieu='chay', mieng='noi'), be('giua', 'dung', 'nghi', turn=.5, dong='bay', dz=.3)],
         b(.55, 'mat:khang', khang=dict(expr='buon', pose='om'))),
'bay2': S([kh('phai', 'om', 'buon', turn=-.6), be('giua', 'chay', 'so', turn=-.6, dong='bay', dz=.3)], b(.45, 'mat:be', be=dict(mieng='noi', expr='cuoito', turn=.5, pose='vay'))),
'bay3': S([kh('phai', 'khoanh', 'ranh', turn=-.5), be('giua', 'hoang', 'soc', dong='len', toc=.7, dz=.4)], b(.12, 'be', [('ting',)]), b(.5, 'mat:khang', [('tia', 'khang')], khang=dict(expr='cuoito', mieng='cuoi', dong='cuoi'))),
# ---------------- chung kết
'chung': V([be('giua', 'mung', 'soc', turn=.3), th('phai', 'om', 'cuoito', cam='phongbi', turn=-.4)], b(.45, 'thay', [('tia', 'thay')]), b(.75, 'mat:be', be=dict(expr='thuong')), may='rong'),
'chung2': V([kh('trai', 'chay', 'gian', tu_x=-6.0, di_giay=.9, kieu='chay')], b(.35, 'khang', [('boing',)], khang=dict(pose='nhay', expr='gian', dz=.9)), chu(.5, '1m30', 1500, 300, 150, '#ffffff'),
            b(.75, 'rong', khang=dict(pose='chongnanh', expr='cuoito', dz=0.0))),
'chung3': V([be('giua', 'dung', 'ranh')], b(.3, 'mat:be'), b(.5, 'rong', [('tia', 'be'), ('boing',)], be=dict(pose='mung', expr='cuoito', dong='len', toc=1.1, mieng='cuoi')), may='be'),
'chung4': V([be('giua', 'mung', 'cuoito', mieng='het', dong='nhay'), na('trai', 'vay', 'cuoito', turn=.5, dong='nhay'), kh('phai', 'khoanh', 'gian', turn=-.5)],
            chu(.25, 'CHIẾN THẮNG!', 960, 230, 140), b(.55, 'mat:be'), may='rong'),
'mic': V([n('mc', 'giua', 'chi', 'cuoito', cam='mic', turn=.5, mieng='noi'), be('trai', 'dung', 'vui', turn=.5), kh('phai', 'khoanh', 'ranh', turn=-.5)],
         b(.5, 'mat:khang', [('no', 'khang')]), b(.78, 'mc+khang', mc=dict(mieng=None))),
'mic2': V([kh('giua', 'ngon', 'ranh', cam='mic', turn=-.5, mieng='het'), be('trai', 'dung', 'so', turn=.5)], b(.45, 'mat:khang', khang=dict(expr='gian')), b(.7, 'mat:be', [('va', 'be')], be=dict(expr='soc'))),
'mic3': V([be('giua', 'dung', 'so', dong='tho')], b(.3, 'mat:be', be=dict(look=(-1, 0))), b(.66, 'be', be=dict(look=(1, .4), expr='nghi')), may='rong'),
'mic4': V([be('giua', 'khoanh', 'ranh', mieng='noi'), kh('phai', 'cam', 'ranh', turn=-.5)], b(.4, 'mat:be', be=dict(expr='cuoito')), b(.65, 'be', [('ting',), ('loe', 'be')], be=dict(expr='soc', mieng=None, dong='bay', dz=.5)), may='be'),
'mic5': V([be('giua', 'hoang', 'soc', dong='len', toc=1.1, dz=.3)], b(.4, 'mat:be', be=dict(expr='khoc')), b(.68, 'rong', be=dict(mieng='het')), may='be'),
'mic6': V([kh('phai', 'chi_len', 'ranh', turn=-.5, mieng='het'), be('giua', 'om', 'so', dong='bay', dz=1.2)],
          b(.35, 'be', be=dict(expr='soc'), khang=dict(mieng=None)), b(.7, 'mat:be', [('va', 'be')], be=dict(pose='lau', expr='so', mieng=None))),
'mic7': P([be('giua', 'hoang', 'khoc', dong='xoay', dz=1.0)], b(.3, 'xa'), b(.62, 'rong', be=dict(mieng='het')), b(.82, 'be', [('va', 'be')], be=dict(pose='bam', dong='lac', cho='cot', neo=(31, -45), rot=NGUOC, dz=0.0, expr='so', mieng='meu')), may='rong', gio=0.0),
# ---------------- quay về cột đèn
'cot': P([treo('so'), me('phai', 'dep', 'gian', tu_x=6.5, di_giay=1.0, kieu='di', **ME_DEP)], b(.55, 'mat:me', [('gian', 'me')]), b(.78, 'me+be', be=dict(expr='soc'))),
'cot2': P([be('giua', 'hoang', 'khoc', dong='bay', dz=1.9, mieng='meu'), me('phai', 'chi', 'gian', turn=-.2, cam='day', tu_x=1.0, di_giay=2.6)],
          b(.4, 'me', me=dict(expr='gian')), b(.7, 'me+be'), may='rong'),
'cot3': V([th('phai', 'ngon', 'nghi', turn=-.5, cam='phongbi', mieng='noi'), be('giua', 'om', 'khoc', dong='bay', dz=.9)], b(.45, 'mat:thay'), b(.7, 'be', [('boing',)], be=dict(expr='buon'), thay=dict(mieng=None))),
'cot4': S([kh('giua', 'quay', 'cuoito', cam='may', mieng='cuoi', dong='cuoi')], chu(.35, '2 TRIỆU LƯỢT XEM', 960, 220, 120), b(.55, 'mat:khang', khang=dict(expr='cuoikhoc'))),
'cot5': B([me('phai', 'dung', 'buon', turn=-.5, mieng='noi'), be('giua', 'dung', 'buon', turn=.4, dong='bay', dz=.4)], b(.45, 'mat:be', be=dict(mieng='noi', expr='cuoito'), me=dict(mieng=None)), may='me+be'),
'cot6': B([me('phai', 'hoang', 'soc', turn=-.5, mieng='het'), be('giua', 'hoang', 'soc', dong='len', toc=1.0, dz=.4)], b(.12, 'be', [('ting',)]), b(.5, 'me+be', [('va', 'be')], me=dict(pose='mung'), be=dict(expr='khoc')), may='rong'),
# ---------------- sinh nhật, bức tranh
'sinhnhat': K([na('giua', 'mung', 'cuoito', cam=None, dong='nhay'), meo('phai', 'vui')], b(.5, 'mat:na'), may='rong'),
'sinhnhat2': K([na('phai', 'gap', 'thuong', turn=-.5, cam='banhkem'), be('giua', 'dung', 'buon', turn=.4, dong='bay', dz=.6)], b(.4, 'na', na=dict(expr='buon')), b(.7, 'na+be', na=dict(expr='thuong', mieng='noi'), be=dict(expr='soc'))),
'tranh': K([na('phai', 'om', 'thuong', turn=-.5, cam='tranh'), be('giua', 'dung', 'soc', turn=.5, dong='bay', dz=.6)], b(.3, 'mat:na'), b(.55, 'na', na=dict(pose='gap')), b(.78, 'na+be', be=dict(expr='thuong'))),
'mui': K([be('giua', 'om', 'soc', cam='tranh', dong='bay', dz=.6)], b(.4, 'mat:be', [('no', 'be')]), chu(.55, 'MŨI CỦ KHOAI', 960, 220, 130), may='be'),
'hoi': K([na('phai', 'om', 'thuong', turn=-.5, mieng='noi', dong='tho'), be('giua', 'om', 'nghi', turn=.5, cam='tranh', dong='bay', dz=.6)], b(.3, 'mat:na'), may='na+be'),
'haiky': K([be('giua', 'om', 'so', cam='tranh', dong='bay', dz=.8)], b(.45, 'mat:be', [('tia', 'be')]), b(.75, 'xa', be=dict(expr='khoc'))),
'nghi': K([na('phai', 'dung', 'thuong', turn=-.5, dong='tho'), be('giua', 'om', 'nghi', cam='tranh', dong='bay', dz=.6)], b(.3, 'mat:be', be=dict(look=(0, .8))), b(.55, 'mat:na'), b(.8, 'na', na=dict(pose='gap', expr='buon')), may='be'),
'nghi2': K([be('giua', 'om', 'thuong', cam='tranh', dong='bay', dz=.6)], b(.45, 'mat:be'), may='be'),
'dep': K([na('phai', 'om', 'thuong', turn=-.5), be('giua', 'vay', 'cuoito', turn=.5, mieng='noi', cam='tranh', dong='bay', dz=.6)], b(.5, 'mat:na', na=dict(expr='cuoito')), may='mat:be'),
'yen': K([be('giua', 'dung', 'soc', cam='tranh', dong='bay', dz=.3)], b(.5, 'mat:be', be=dict(expr='nghi')), may='be'),
'yen2': K([na('phai', 'mung', 'cuoito', turn=-.4, dong='nhay'), be('giua', 'om', 'thuong', turn=.4, cam='tranh')], b(.45, 'mat:be', be=dict(expr='cuoito')), may='na+be'),
'yen3': K([be('giua', 'dung', 'soc', cam='tranh'), na('phai', 'dung', 'vui', turn=-.4)], b(.2, 'mat:be', [('ting',), ('loe', 'be')]), b(.65, 'na+be', be=dict(expr='cuoito'))),
# ---------------- nặng lại
'nang': N([be('can', 'cam', 'nghi')], b(.35, 'mat:be', be=dict(expr='soc')), b(.7, 'be', [('ting',)], be=dict(pose='ngon', expr='ranh'))),
'nang2': B([me('phai', 'dung', 'thuong', turn=-.5), be('giua', 'om', 'thuong', turn=.5, mieng='noi', cam='bat')], b(.45, 'mat:me', me=dict(expr='cuoito')), b(.8, 'me+be', [('ting',)], me=dict(pose='om'))),
'nang3': B([bo('trai', 'dung', 'thuong', turn=.5), be('giua', 'chi', 'cuoito', turn=-.5, mieng='noi')], b(.45, 'mat:bo', bo=dict(expr='cuoito', mieng='cuoi')), b(.8, 'bo+be', [('ting',)], bo=dict(pose='mung'))),
'nang4': S([be('giua', 'cam', 'nghi', dong='tho')], b(.4, 'mat:be', be=dict(expr='vui')), b(.7, 'be', be=dict(pose='chongnanh', expr='ranh'))),
'nang5': V([th('phai', 'khoanh', 'nghi', turn=-.5), be('giua', 'chi', 'buon', turn=.5, mieng='noi')], b(.45, 'mat:thay', be=dict(mieng=None)), b(.72, 'thay+be', [('ting',)], thay=dict(expr='soc', pose='hoang'))),
'nang6': S([kh('phai', 'khoanh', 'gian', turn=-.6), be('giua', 'chongnanh', 'gian', turn=.5, mieng='noi')], b(.45, 'be', be=dict(expr='thuong', pose='vay')), b(.7, 'mat:khang', [('no', 'khang')], khang=dict(expr='soc'))),
'nang7': S([kh('phai', 'dung', 'soc', turn=-.5, dong='tho'), be('giua', 'dung', 'thuong', turn=.5)], b(.3, 'mat:khang', khang=dict(expr='buon', mieng='noi')), b(.66, 'khang+be', khang=dict(expr='thuong', pose='om', mieng=None), be=dict(expr='cuoito'))),
'dat': S([be('giua', 'mung', 'soc', dong='xuong', sau=1.2, dz=1.2)], b(.55, 'mat:be', [('va', 'be')], be=dict(expr='cuoito', dong=None, dz=0.0)), may='rong'),
'cuoi': B([me('phai', 'chongnanh', 'nghi', turn=-.5, mieng='noi'), be('giua', 'dung', 'so', turn=.4)], b(.6, 'mat:be', [('no', 'be')], be=dict(expr='soc'), me=dict(mieng=None))),
'cuoi2': N([be('giua', 'dung', 'nghi', look=(0, -1))], b(.35, 'mat:be'), b(.66, 'be', be=dict(pose='om', cam='sach', expr='buon', look=None)), may='be'),
# ---------------- mẹ
'me': B([me('phai', 'dung', 'vui', turn=-.3, dong='tho')], b(.5, 'me'), may='rong', gio=.3),
'me2': B([me('phai', 'om_bung', 'soc')], b(.45, 'mat:me', [('va', 'me'), ('loe', 'me')]), chu(.5, 'RẦM!', 1450, 640, 190), may='me'),
'me3': B([be('giua', 'dung', 'soc', turn=.6, cam='da')], b(.35, 'mat:be', [('no', 'be')]), may='be'),
'me4': B([me('phai', 'dung', 'so', dong='len', toc=.45, dz=.2), be('giua', 'hoang', 'soc', turn=.6)], b(.5, 'mat:be'), may='me+be'),
'me5': B([me('phai', 'dung', 'thuong', turn=-.3, mieng='noi', dong='bay', dz=.6)], b(.26, 'mat:me'), b(.52, 'me', me=dict(expr='vui')), b(.76, 'mat:me', me=dict(expr='buon')), may='me'),
'me6': B([me('phai', 'om', 'buon', dong='bay', dz=.8), be('giua', 'dung', 'buon', turn=.6)], b(.45, 'mat:be', be=dict(expr='khoc')), may='me+be'),
'me7': B([me('phai', 'dung', 'soc', dong='bay', dz=1.2), be('giua', 'chi_len', 'khoc', turn=.6, dx=.9)], b(.45, 'mat:be', be=dict(mieng='noi')), b(.75, 'mat:me', be=dict(mieng=None)), may='me+be'),
'me8': B([me('phai', 'om', 'buon', dong='bay', dz=1.2), be('giua', 'chi_len', 'gian', turn=.6, dx=.9, mieng=None)], b(.3, 'mat:me', me=dict(turn=.3)), b(.6, 'mat:be', [('tia', 'be')], be=dict(mieng='noi', expr='khoc')), may='me+be'),
'me9': B([me('phai', 'om', 'buon', dong='bay', dz=1.2)], b(.66, 'mat:me', me=dict(expr='khoc', mieng='noi')), may='me'),
'me10': B([me('phai', 'om', 'thuong', dong='xuong', sau=.7, dz=1.2), be('giua', 'chi_len', 'thuong', turn=.6, dx=.9)], b(.5, 'me+be'), may='me+be'),
'me11': B([me('phai', 'gap', 'cuoito', turn=-.5, cam='thit'), be('trai', 'gap', 'cuoito', turn=.5, cam='thit')], b(.45, 'me+be', me=dict(mieng='cuoi'), be=dict(mieng='cuoi')), may='rong'),
'het': T([be('tu_trai', 'om', 'thuong', cam='lon', turn=.5, dong='tho')], b(.35, 'rong', be=dict(expr='vui')), b(.6, 'be', be=dict(expr='cuoito')), chu(.62, '17.000', 1500, 300, 170), goc='tu', may='rong'),
}
