"""Dao dien tu dong cho canh HOI THOAI (thay cho cam() cu chi biet zoom cham vao nguoi dang noi).

Moi cau thoai duoc gan mot KIEU MAY theo cam xuc (KIND) va thu tu:
  punch  - bat vao mat nguoi noi (zoom giat roi giu), hoi nghieng may (roll) - cau gian du/hoang loan/soc
  push   - can canh, dan cham vao mat
  med    - trung canh, hoi lech ve phia nguoi doi thoai
  ots    - qua vai: tieu diem nam giua nguoi noi va nguoi nghe
  two    - toan canh nhom (he thong/ cau trung tinh)
  react  - cau dai (>3s): doan cuoi cat sang MAT NGUOI NGHE phan ung
Doi nguoi noi/doi kieu may: LIA NHANH (whip-pan ~0.18s) tu may cu sang may moi thay vi nhay cut.
Cong them: may cam tay rung nhe, hoi tho (zoom), nguoi noi buoc tien ve phia ban dong dien, nguoi nghe lui/giat nay khi nghe cau gat,
nhan vat dung lac lu nhe (trong luong doi chan).

Dung: director.cam(S, TL, t, cast_x, z0, z1, wide, fy)  (cung chu ky cam() cu; z0/wide chi la goi y ti le: canh rong -> may rong).
TL.KIND = KIND, TL.CAST = cast (play.run gan).
Cho dung: room() gian nhan vat theo be ngang that de khong ai che mat ai; dong qua thi thu nho ca nhom."""
import math, hashlib

def _ease(u): u = max(0.0, min(1.0, u)); return u*u*(3-2*u)
def _lerp(a, b, u): return a+(b-a)*u
def _h(s): return int(hashlib.md5(s.encode()).hexdigest()[:6], 16)

STYLE_BY_KIND = {'rage': 'punch', 'panic': 'punch', 'shock': 'punch', 'smug': 'ots', 'scheme': 'ots', 'deadpan': 'med', 'sys': 'two',
                 'joy': 'push', 'plead': 'push', 'sad': 'push', 'confused': 'med', 'dizzy': 'med', 'neutral': None}
ROLL_KIND = {'rage': 1.8, 'panic': -2.2, 'shock': 1.4, 'scheme': -1.2}


def _lines(TL):
    if not hasattr(TL, '_dir_lines'):
        ids = sorted([k for k, v in TL.SCHED.items() if v[2] == 'line'], key=lambda k: TL.SCHED[k][0]); TL._dir_lines = ids
    return TL._dir_lines


def _style(TL, lid, idx, ks):
    st = STYLE_BY_KIND.get(ks)
    if st is None: st = ('med', 'push', 'ots')[idx % 3]
    return st


def _listener(xs, who):
    others = [(abs(x-xs[who]), w) for w, x in xs.items() if w != who]
    return min(others)[1] if others else None


def _shot(TL, lid, uu, dur, xs, f, wide0, fy, idx):
    """trang thai may (focus x,y, zoom, roll do) cua cau lid tai tien do uu (0..1)"""
    who = TL.LINFO[lid][0]; ks, kl = TL.KIND.get(lid, ('neutral', 'neutral')) if hasattr(TL, 'KIND') else ('neutral', 'neutral')
    st = _style(TL, lid, idx, ks)
    if who not in xs or who == 'sys': st = 'two'
    avg = sum(xs.values())/len(xs) if xs else 960; tsec = uu*dur
    lis = _listener(xs, who) if who in xs else None
    roll = ROLL_KIND.get(ks, 0.0)*math.exp(-tsec*1.5) if st == 'punch' else 0.0
    if st == 'two' or not xs or who not in xs:
        return (avg, fy-30, _lerp(1.15, 1.28, _ease(uu))*f, 0.0), 'two'
    sx = xs[who]
    if st == 'punch':
        z = (_lerp(2.0, 1.72, _ease(tsec/.32)) if tsec < .32 else _lerp(1.72, 1.82, _ease((tsec-.32)/max(dur-.32, .1))))*f
        return (sx, fy, z, roll), st
    if st == 'push': return (sx, fy, _lerp(1.5, 1.82, _ease(uu))*f, 0.0), st
    if st == 'med':
        ox = (xs[lis]-sx)*.14 if lis else 0
        return (sx+ox, fy-10, _lerp(1.28, 1.42, _ease(uu))*f, 0.0), st
    if st == 'ots':
        ox = (xs[lis]-sx)*.32 if lis else 0
        return (sx+ox, fy-5, _lerp(1.36, 1.55, _ease(uu))*f, -.6 if ks == 'scheme' else 0.0), st
    return (sx, fy, 1.5*f, 0.0), st


_EXT = {}


def extents(TL, w):
    """be ngang (trai, phai) tinh bang pixel cua phan dau va vai nhan vat, do that bang cach ve thu mot lan"""
    c = getattr(TL, 'CAST', {}).get(w)
    if not c: return 165.0, 165.0
    key = (c['fn'], c['R'], str(sorted(c.get('kw', {}).items())))
    if key not in _EXT:
        import numpy as np
        from stage import render_char
        R = c['R']; _, al = render_char(c['fn'], 960, 900, R, {}, dict(c.get('kw', {})))
        col = np.where((al[max(0, int(900-2.9*R)):int(900-1.7*R)] > .5).any(0))[0]
        _EXT[key] = (min(960-col[0], 4.0*R), min(col[-1]-960, 4.0*R)) if len(col) else (1.3*R, 1.3*R)
    return _EXT[key]


def room(S, TL, xs, margin=40.0):
    """gian cho theo thu tu trai-phai sao cho hai nguoi canh nhau khong de dau len nhau. Tra ve (vi tri moi, ti le thu nho).
    Vi tri la ham lien tuc cua vi tri goc (trung binh cua luot don trai va luot don phai) nen nguoi dang di khong bi giat."""
    vis = sorted([w for w in xs if w != 'sys'], key=lambda w: xs[w])
    if len(vis) < 2 or S.get('no_fit'): return xs, 1.0
    ex = [extents(TL, w) for w in vis]
    need = [ex[i][1]+ex[i+1][0] for i in range(len(vis)-1)]
    c = max(.6, min(1.0, (1920-2*margin)/(ex[0][0]+sum(need)+ex[-1][1])))
    lo = min(margin+ex[0][0]*c, xs[vis[0]]); hi = max(1920-margin-ex[-1][1]*c, xs[vis[-1]])
    a = []; b = [0.0]*len(vis)
    for i, w in enumerate(vis): a.append(max(xs[w], lo) if i == 0 else max(xs[w], a[-1]+need[i-1]*c))
    for i in range(len(vis)-1, -1, -1): b[i] = min(xs[vis[i]], hi) if i == len(vis)-1 else min(xs[vis[i]], b[i+1]-need[i]*c)
    for i in range(len(vis)):          # ca hai luot deu phai nam trong [lo, hi], neu khong nguoi ngoai cung bi day ra khoi khung
        a[i] = min(a[i], hi-sum(need[i:])*c); b[i] = max(b[i], lo+sum(need[:i])*c)
    out = dict(xs); out.update({w: (a[i]+b[i])/2 for i, w in enumerate(vis)})
    return out, c


def cam(S, TL, t, cast_x, z0=1.5, z1=1.68, wide=(1.25, 1.4), fy=700):
    lid = S['lid']; xs = {w: x for w, x in cast_x.items() if w in S['show']}
    xs, shrink = room(S, TL, xs)
    S.setdefault('x', {}).update(xs)
    f = max(.55, min(1.0, z0/1.5)); wide0 = wide[0]
    sw = (3.0*math.sin(t*1.3)+1.4*math.sin(t*3.3), 2.0*math.sin(t*1.7))
    if lid and xs:
        ids = _lines(TL); idx = ids.index(lid); a, b = TL.SCHED[lid][0], TL.SCHED[lid][1]; dur = b-a; uu = (t-a)/max(dur, 1e-3); tsec = t-a
        (fx, fyy, z, roll), st = _shot(TL, lid, uu, dur, xs, f, wide0, fy, idx)
        # cau dai: doan cuoi cat sang nguoi nghe phan ung
        who = TL.LINFO[lid][0]
        if st not in ('two',) and dur > 3.0 and uu > .66 and who in xs:
            lis = _listener(xs, who)
            if lis: fx, fyy, z, roll = xs[lis], fy, 1.45*f, 0.0; st = 'react'
        # lia nhanh tu may cu (cuoi cau truoc) sang may moi
        if idx > 0 and tsec < .18:
            pl = ids[idx-1]; pa, pb = TL.SCHED[pl][0], TL.SCHED[pl][1]
            if TL.SCHED[pl][1] >= a-.45:
                (pfx, pfy, pz, pr), _ = _shot(TL, pl, 1.0, pb-pa, xs, f, wide0, fy, idx-1)
                k = _ease(tsec/.18); fx = _lerp(pfx, fx, k); fyy = _lerp(pfy, fyy, k); z = _lerp(pz, z, k); roll = _lerp(pr, roll, k)
        S['focus'] = (fx+sw[0], fyy+sw[1]); S['zoom'] = max(1.0, z)*(1+.005*math.sin(t*.9)); S['roll'] = roll
        life(S, TL, t, xs, lid, tsec, who); crowd(S, TL, t, xs, lid, tsec, who); resize(S, xs, shrink); fit(S, TL); headroom(S, TL)
    elif xs:
        avg = sum(xs.values())/len(xs); S['focus'] = (avg+sw[0], fy-30+sw[1]); S['zoom'] = max(1.0, _lerp(wide[0], wide[1], .5))
        life(S, TL, t, xs, None, 0, None); crowd(S, TL, t, xs, None, 0, None); resize(S, xs, shrink); fit(S, TL); headroom(S, TL)


def resize(S, xs, c):
    if c >= 1: return
    RS = S.setdefault('rs', {})
    for w in xs:
        if w != 'sys': RS[w] = RS.get(w, 1.0)*c


def fit(S, TL=None, margin=200):
    """canh rong/trung: lui may cho du ca nhom va chinh tieu diem de khong ai bi cat o mep khung (can canh thi de nguyen)."""
    X = S.setdefault('x', {}); vis = [w for w in S['show'] if w in X and w != 'sys' and -100 < X[w] < 2020]
    if len(vis) < 2 or S.get('no_fit'): return
    z = max(1.0, S.get('zoom', 1.0))
    if z > 1.25: return
    lo, hi = min(X[w] for w in vis), max(X[w] for w in vis)
    for w in vis:                                                    # than ngua dai ve phia duoi: chua them cho
        c = getattr(TL, 'CAST', {}).get(w)
        if c and c['fn'].__name__ == 'horse':
            tail = 340.0*c['R']/105-margin
            if c.get('kw', {}).get('flip'): hi = max(hi, X[w]+tail)
            else: lo = min(lo, X[w]-tail)
    z = max(1.0, min(z, 1920.0/(hi-lo+2*margin))); S['zoom'] = z; half = 960.0/z
    fx, fy_ = S.get('focus', (960, 650))
    a, b = hi+margin-half, lo-margin+half
    S['focus'] = ((lo+hi)/2 if a > b else max(a, min(b, fx)), fy_)


def headroom(S, TL, gap=24.0):
    """nâng máy để đỉnh mũ / sừng của người đang ở giữa khung không bị mép trên cắt. Chỉ nâng, không hạ."""
    feet = getattr(TL, 'FEET', None)
    if not feet or S.get('no_fit'): return
    import groupshot
    z = max(1.0, S.get('zoom', 1.0)); fx, fy = S.get('focus', (960, 650)); X = S.get('x', {})
    tops = []
    for w in S['show']:
        c = TL.CAST.get(w)
        if not c or c.get('orb') or w not in X or abs(X[w]-fx) > 960.0/z*.7: continue
        h = min(groupshot._top(TL, w), 5.2*c['R'])*S.get('rs', {}).get(w, 1.0)          # không tính hào quang / mây
        tops.append(feet+c.get('dy', 0)+S['dy'].get(w, 0)-h)
    if tops: S['focus'] = (fx, max(540.0/z, min(fy, min(tops)-gap+540.0/z)))


# ------------------------------------------------------------------ CANH DONG NGUOI (muc 2): xep tang chieu sau, khong dung thanh mot hang ngang
def crowd(S, TL, t, xs, lid, tsec, who):
    """>=3 nhan vat: nguoi dang noi nhich len truoc + phong to nhe (chuyen mem .3s), nguoi vua noi xong lui ve; nguoi nghe lui nhe.
    Tat ca dung mot hang (cho da do room() gian): khong xep hang sau vi nhan vat chibi to, nguoi sau se bi che mat."""
    vis = [w for w in xs if w in S['show'] and w != 'sys']
    if len(vis) < 3: return
    D = S['dy']; RS = S.setdefault('rs', {}); DP = S.setdefault('depth', {}); CD = S.setdefault('crowd_dy', {})
    prev = None
    if lid:
        ids = _lines(TL); idx = ids.index(lid)
        if idx > 0 and TL.SCHED[ids[idx-1]][1] >= TL.SCHED[lid][0]-.6: prev = TL.LINFO[ids[idx-1]][0]
    k = _ease(tsec/.3) if lid else 1.0
    for w in vis:
        fwd = 0.0
        if lid and w == who: fwd = k
        elif lid and w == prev: fwd = 1-k
        rs = _lerp(1.0, 1.05, fwd); dy = _lerp(0.0, 22, fwd)
        if lid and who in vis and w != who: rs *= 1-.03*k; dy -= 6*k   # nguoi nghe lui nhe ra sau
        RS[w] = rs; DP[w] = 2*fwd; CD[w] = dy
        D[w] = D.get(w, 0)+dy

# ------------------------------------------------------------------ DIEN XUAT TOAN THAN (muc 1 lo trinh nang cap)
_CALM = ('deadpan', 'neutral', 'sys', 'sad')
SLOT = dict(rage=.36, panic=.28, shock=.5, joy=.42, smug=.8, scheme=.7, plead=.6, confused=.7, deadpan=1.3, sad=1.2, neutral=1.4, sys=9.0, dizzy=.5)
LISTEN_POSE = dict(shock='headhold', panic='headhold', rage='hips', joy='cheer', plead='pray', smug='cross', scheme='cross', confused='shrug', sad='headhold')
WALKERS = ('rage', 'panic', 'scheme', 'smug', 'joy', 'plead')


def _gest_seq(ks, lid):
    import acting
    g = list(acting.KINDS.get(ks, acting.KINDS['neutral'])['gest'])
    if ks in ('smug', 'scheme', 'confused', 'deadpan', 'neutral', 'plead'): g = g+['stand']   # nghi giua cac dong tac cho tu nhien
    r = _h(lid or 'x') % max(1, len(g)); return g[r:]+g[:r]


def body(S, TL, t, w, lid, tsec, who, ks, kl, avg_x, x):
    """dong tac TOAN THAN cho 1 nhan vat: nguoi noi (di chuyen thuc, dong tac tay theo nhip + chuyen mem, nghieng nguoi, nay theo am luong, nen-xoay khi bat dau cau),
    nguoi nghe (phan ung bang dang nguoi + giat nay). Chi dung khi dang o dang 'stand' (scene khong co dang rieng)."""
    D = S['dy']; EX = S.setdefault('ex', {}).setdefault(w, {}); B = S['base'].get(w, {})
    plain = B.get('pose', 'stand') == 'stand' and not B.get('pose_mix')
    direction = 1 if avg_x >= x else -1
    ph = (_h(w) % 628)/100.0
    tilt = .03*math.sin(t*.9+ph)+.016*math.sin(t*2.1+ph*3)                          # chuyen trong tam nhe khi dung
    sy = 1+.008*math.sin(t*2.6+ph)                                                  # tho
    pose = None; mix = None
    spk = lid is not None and w == who
    if spk:
        speaking = TL.talking(lid, t); env = TL.env_at(t, lid) if speaking else 0.0
        K = ks if ks in SLOT else 'neutral'; seq = _gest_seq(K, lid); slot = SLOT[K]
        i = int(tsec/slot); fr = (tsec/slot)-i
        cur = seq[i % len(seq)]; prv = seq[(i-1) % len(seq)] if i > 0 else 'stand'
        if plain and speaking: pose = cur; mix = (prv, cur, _ease(fr/.32))
        # buoc di thuc su: 0.45s dau cau, chan di xen ke theo nhip buoc (chi kieu cau co 'nang luong')
        if K in WALKERS and tsec < .45 and plain and not (TL.u_of(lid, t) > .97):
            pose = 'walk_a' if int(tsec*9) % 2 == 0 else 'walk_b'; mix = None
        # nen xuong truoc, bat len khi bat dau cau (anticipation + overshoot)
        if tsec < .1: sy *= 1-.05*_ease(tsec/.1); EX_sx = 1.04
        elif tsec < .32: u = (tsec-.1)/.22; sy *= 1+.07*math.sin(math.pi*u)*(1-u*.4); EX_sx = 1-.03*math.sin(math.pi*u)
        else: EX_sx = 1.0
        EX['sx'] = EX_sx*(1-.05*env); sy *= 1+.11*env         # giu nay/phinh theo am luong (acting.perform bi override boi ex)
        lean = {'rage': .10, 'scheme': .07, 'smug': .05, 'joy': .06, 'plead': .09, 'panic': -.07, 'shock': -.10}.get(K, .03)
        crowded = sum(v != 'sys' for v in S['show']) >= 5              # dong nguoi: nghieng it, khong de len nguoi ben canh
        tilt += direction*lean*1.5*(.4+.6*env)*(.3 if crowded else 1.0)
        if K in ('rage', 'panic', 'joy') and speaking: D[w] = D.get(w, 0)-max(0.0, env-.45)*34*abs(math.sin(t*11))      # nhun theo nhan manh
        if K == 'shock' and tsec < .3: D[w] = D.get(w, 0)-26*math.sin(math.pi*min(1, tsec/.3)); tilt -= direction*.16*math.sin(math.pi*min(1, tsec/.3))
    else:
        if lid:
            a = max(0.0, tsec-.12)
            tp = LISTEN_POSE.get(kl)
            if tp and plain and kl in SLOT and tsec > .12:
                mix = ('stand', tp, _ease(a/.25)); pose = tp
            if who is not None and TL.talking(lid, t):   # gat gu theo nhip nguoi noi
                D[w] = D.get(w, 0)-5*abs(math.sin(t*5.2+ph))*TL.env_at(t, lid); tilt += .02*math.sin(t*2.6+ph)
            if kl in ('joy',) and tsec > .2: D[w] = D.get(w, 0)-7*abs(math.sin(t*8+ph))
            if kl in ('rage', 'panic', 'shock'): tilt -= direction*.05*_ease(a/.2)*math.exp(-a*.5)
    if pose and plain:
        EX['pose'] = pose
        if mix and mix[0] != mix[1]: EX['pose_mix'] = mix
    EX['tilt'] = EX.get('tilt', 0)+tilt
    EX['sy'] = EX.get('sy', 1)*sy

def life(S, TL, t, xs, lid, tsec, who):
    """dung lac lu + nguoi noi buoc tien, nguoi nghe lui/nay khi nghe cau gat"""
    X = S.setdefault('x', {}); D = S['dy']
    ks, kl = (TL.KIND.get(lid, ('neutral', 'neutral')) if (lid and hasattr(TL, 'KIND')) else ('neutral', 'neutral'))
    avg = sum(xs.values())/len(xs) if xs else 960
    for w, x in xs.items():
        ph = (_h(w) % 628)/100.0; off = 5*math.sin(t*1.05+ph)+2*math.sin(t*2.3+ph*2)
        direction = 1 if avg >= x else -1
        if lid and w == who:
            off += direction*16*_ease(tsec/.25)*(0 if len(xs) >= 5 else 1)                                       # buoc tien vao cuoc noi chuyen
            if ks in ('joy',): D[w] = D.get(w, 0)-9*abs(math.sin(t*9))                # vui: nay nay
        elif lid and ks in ('rage', 'panic', 'shock') and w != who:
            a = max(0.0, tsec)
            off -= direction*24*_ease(a/.18)*math.exp(-a*.7)                          # nguoi nghe giat lui
            if a < .4: D[w] = D.get(w, 0)-20*math.sin(math.pi*min(1, a/.4))          # nay len
        X[w] = X.get(w, x)+off
        body(S, TL, t, w, lid, tsec, who, ks, kl, avg, x)
