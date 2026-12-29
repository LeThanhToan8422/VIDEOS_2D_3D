"""Canh dong nguoi (>=5): thay vi ca hang ngang, cat sang goc trung chi co nguoi noi + 2 nguoi nghe, dung cach nhau du xa.
Cau dau va cau cuoi canh van la goc rong. Ban mau cho duyet: chi bat khi goi groupshot.enable() TRUOC khi nap build.py."""
import math
import director as D

GAP = 80.0            # khoang trong giua hai nguoi
ORB = 340.0           # cho danh cho qua cau System o mep phai
ZMAX = 1.55
_TOP = {}


def _top(TL, w):
    """chieu cao that cua nhan vat (chan -> ngon mu), do bang cach ve thu mot lan"""
    c = TL.CAST[w]; key = (c['fn'], c['R'], str(sorted(c.get('kw', {}).items())))
    if key not in _TOP:
        import cairo
        r = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None); c['fn'](cairo.Context(r), 0, 0, c['R'], {}, **c.get('kw', {}))
        _TOP[key] = -r.ink_extents()[1]
    return _TOP[key]


def _name(c): return getattr(c['fn'], '__name__', '')


def _span(TL, w):
    """be ngang trai, phai cua mot nguoi; ngua tinh ca than dai phia sau"""
    l, r = D.extents(TL, w); c = TL.CAST[w]
    if _name(c) == 'horse':
        tail = 340.0*c['R']/105
        if c.get('kw', {}).get('flip'): r = max(r, tail)
        else: l = max(l, tail)
    return l, r


def group(TL, xs, idx):
    """nhom hien tren hinh o cau thu idx. Nguoi noi da co trong nhom thi giu nguyen goc may (do cat vun)."""
    order = sorted((w for w in xs if w != 'sys'), key=lambda w: xs[w])
    g, prev = [], None
    for lid in D._lines(TL)[:idx+1]:
        s = TL.LINFO[lid][0]
        if s not in order: continue
        if s not in g:
            g = [s] + ([prev] if prev in order and prev != s else [])
            for w in sorted(order, key=lambda w: abs(order.index(w)-order.index(s))):
                if len(g) >= 3: break
                if w not in g: g.append(w)
        prev = s
    return sorted(g or order[:3], key=order.index)


def shot(S, TL, t, xs, lid, idx):
    g = group(TL, xs, idx); orb = S.get('orb', 0) > .02 and 'sys' in TL.CAST
    spans = [_span(TL, w) for w in g]
    total = sum(l+r for l, r in spans)+GAP*(len(g)-1)+(ORB if orb else 0)
    tall = max(_top(TL, w) for w in g)
    cap = max(1.0, 600.0/tall) if S['screen'] else ZMAX                    # co bang chu (day bang o y~266) thi dinh mu phai nam duoi bang
    z = max(1.0, min(cap, 1920.0/(total+180), 886.0/(tall+80)))   # chua dinh mu o mep tren
    half = 960.0/z
    centre = max(half, min(1920-half, sum(xs[w] for w in g)/len(g)))     # giu nen dung phia cua nhom do
    centre = max(total/2+20, min(1900-total/2, centre))
    x = centre-total/2; new = {}
    for w, (l, r) in zip(g, spans):
        new[w] = x+l; x += l+r+GAP
    if orb:                                                              # qua cau dung o khoang trong danh rieng ben phai
        TL.CAST['sys']['x'] = x-GAP+ORB*.62; TL.CAST['sys']['orb_dy'] = -430
    S['show'] &= set(g)
    a, b = TL.SCHED[lid][0], TL.SCHED[lid][1]; uu = max(0.0, min(1.0, (t-a)/max(b-a, 1e-3))); who = TL.LINFO[lid][0]
    S.setdefault('x', {}).update(new)
    S['focus'] = (centre+3.0*math.sin(t*1.3), 880-346.0/z+2.0*math.sin(t*1.7))   # chan nguoi luon o ~82% chieu cao khung
    S['zoom'] = z*(1+.02*uu); S['roll'] = 0.0
    D.life(S, TL, t, new, lid, t-a, who); D.crowd(S, TL, t, new, lid, t-a, who)


def enable():
    old = D.cam

    def cam(S, TL, t, cast_x, *a, **kw):
        lid = S['lid']; xs = {w: x for w, x in cast_x.items() if w in S['show'] and w != 'sys'}
        if lid and len(xs) >= 5:
            ids = D._lines(TL); idx = ids.index(lid)
            if 0 < idx < len(ids)-1: return shot(S, TL, t, xs, lid, idx)
        return old(S, TL, t, cast_x, *a, **kw)

    D.cam = cam
