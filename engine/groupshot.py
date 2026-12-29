"""Canh dong nguoi (>=5): thay vi ca hang ngang, cat sang goc trung chi co nguoi noi + 2 nguoi nghe, dung cach nhau du xa.
Cau dau va cau cuoi canh van la goc rong. play.py tu bat cho canh thoai thuong (nguoi dung duyet 2026-12-29).
Khong dung cho canh danh / di lai / bay (suits()), va khung co dao cu hay nguoi ngoi/bay thi giu goc cu."""
import math, pathlib
import director as D

GAP = 120.0           # khoang trong giua hai nguoi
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
        tail = 385.0*c['R']/105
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


def raised(S, TL, w):
    """ngoi ngai / lo lung: giu nguyen cho, khong xep vao nhom"""
    return abs(S.get('dy', {}).get(w, 0)+TL.CAST[w].get('dy', 0)) > 30


def alive(S, TL, t, xs, lid, who, k):
    """cu dong + dien xuat, roi moi thu nho k lan: director.crowd() ghi de S['rs'] nen ti le phai ap SAU CUNG"""
    a = TL.SCHED[lid][0] if lid else 0.0
    D.life(S, TL, t, xs, lid, t-a, who); D.crowd(S, TL, t, xs, lid, t-a, who)
    if k < 1:
        for w in xs: S.setdefault('rs', {})[w] = S.get('rs', {}).get(w, 1.0)*k


def put_orb(TL, x, dy=-430):
    if 'sys' in TL.CAST: TL.CAST['sys']['x'] = x; TL.CAST['sys']['orb_dy'] = dy


def solo(S, TL, t, xs, lid, who):
    """nguoi ngoi ngai / lo lung dang noi: can rieng nguoi do"""
    c = TL.CAST[who]; a, b = TL.SCHED[lid][0], TL.SCHED[lid][1]; uu = max(0.0, min(1.0, (t-a)/max(b-a, 1e-3)))
    x = xs[who] if abs(xs[who]-960) < 200 else 960.0                              # chi co mot nguoi: khong de lech sang mep
    h = min(_top(TL, who), 5.2*c['R'])                                            # khong tinh hao quang / may; du cho sung va long mu
    top = c.get('dy', 0)+S.get('dy', {}).get(who, 0)-h
    z = max(1.35, min(ZMAX, 700.0/h))*(1+.03*uu)
    S['show'] &= {who}; S.setdefault('x', {})[who] = x
    put_orb(TL, x+360)
    S['focus'] = (x, 880+top+430.0/z); S['zoom'] = z; S['roll'] = 0.0
    D.life(S, TL, t, {who: x}, lid, t-a, who)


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
        put_orb(TL, x-GAP+ORB*.62)
    S['show'] &= set(g)
    a, b = TL.SCHED[lid][0], TL.SCHED[lid][1]; uu = max(0.0, min(1.0, (t-a)/max(b-a, 1e-3))); who = TL.LINFO[lid][0]
    S.setdefault('x', {}).update(new)
    feet, k = 886.0, 1.0
    if S['screen']: feet, k = 930.0, min(1.0, 570.0/(tall*z))                     # bang chu chiem phan tren: ha chan, thu nho
    S['focus'] = (centre+3.0*math.sin(t*1.3), 880-(feet-540.0)/z+2.0*math.sin(t*1.7))   # chan nguoi o ~82-86% chieu cao khung
    S['zoom'] = z*(1+.02*uu); S['roll'] = 0.0
    alive(S, TL, t, new, lid, who, k)
    D.headroom(S, TL, gap=40.0)                                          # sau khi người nói được phóng to mới đo đầu




def rows(S, TL, t, xs, lid):
    """goc rong du ca doi: mot hang, thu nho vua du de khong ai chong len ai"""
    order = sorted((w for w in xs if w != 'sys'), key=lambda w: xs[w])
    high = [w for w in order if raised(S, TL, w)]
    order = [w for w in order if w not in high]
    horse = [w for w in order if _name(TL.CAST[w]) == 'horse']
    order = [w for w in order if w not in horse]
    if horse and len(order) % 2: order.append(None)              # ngua phai o hang truoc, sat mep phai
    order += horse
    order = [w for w in order if w is not None]
    orb = 'sys' in TL.CAST and S.get('orb', 0) > .02
    left, right = 60.0, 1600.0 if orb else 1870.0
    holes = sorted((xs[w]-170, xs[w]+170) for w in high)                          # chua cho cho nguoi ngoi / lo lung
    spans = [_span(TL, w) for w in order]
    need = sum(l+r for l, r in spans)+40.0*max(0, len(order)-1)
    room = right-left-sum(b-a for a, b in holes)
    k = min(1.0, room/max(1.0, need+max((l+r for l, r in spans), default=0)*.5*len(holes)))
    new = {w: xs[w] for w in high}
    for w in high: S.setdefault('depth', {})[w] = -1.0
    def place(k, start):
        x, out = start, {}
        for w, (l, r) in zip(order, spans):
            for a, b in holes:
                if x+(l+r)*k > a and x < b: x = b
            out[w] = x+l*k; x += (l+r+40.0)*k
        return out, x-40.0*k
    start = left+max(0.0, room-need*k)/2; got, end = place(k, start)
    while end > right and k > .4:                                                # nhay qua cho ngai lam phi cho: thu them
        start = left; k *= .96; got, end = place(k, start)
    new.update(got)
    if S['screen']: k *= .8                                                      # co bang chu o tren
    a, b = (TL.SCHED[lid][0], TL.SCHED[lid][1]) if lid else (0.0, 1.0)
    uu = max(0.0, min(1.0, (t-a)/max(b-a, 1e-3)))
    S.setdefault('x', {}).update(new); S['zoom'] = 1.0+.03*uu; S['focus'] = (960, 556); S['roll'] = 0.0
    put_orb(TL, 1760)
    who = TL.LINFO[lid][0] if lid else None
    S.setdefault('no_fx', set()).update(w for w in new if w != who)   # du ca doi: bieu tuong cam xuc chi o nguoi dang noi
    alive(S, TL, t, new, lid, who, k)


def suits(scene_dir):
    """canh danh, di lai, bay: nhan vat duoc dat vi tri theo kich ban, khong duoc xe dich"""
    try: src = (pathlib.Path(scene_dir)/'build.py').read_text('utf-8')
    except OSError: return False
    return not any(k in src for k in ('fightfx', 'walk(', "S['sky']", 'A.sky', 'action.sky'))


def enable():
    if getattr(D.cam, 'group', False): return
    old = D.cam

    def cam(S, TL, t, cast_x, *a, **kw):
        lid = S['lid']; xs = {w: x for w, x in cast_x.items() if w in S['show'] and w != 'sys'}
        low = {w: x for w, x in xs.items() if not raised(S, TL, w)}
        if len(xs) >= 5 and len(low) >= 3 and not S.get('items'):             # co dao cu: giu goc cu
            ids = D._lines(TL); idx = ids.index(lid) if lid else -1
            if 0 < idx < len(ids)-1 or (idx >= 0 and S['screen']):            # co bang chu: cat nhom, khong dan du ca doi duoi bang
                who = TL.LINFO[lid][0]
                if who in xs and who not in low: return solo(S, TL, t, xs, lid, who)
                return shot(S, TL, t, low, lid, idx)
            return rows(S, TL, t, xs, lid)                              # cau dau / cuoi / mo canh: du ca doi
        return old(S, TL, t, cast_x, *a, **kw)

    cam.group = True; D.cam = cam
