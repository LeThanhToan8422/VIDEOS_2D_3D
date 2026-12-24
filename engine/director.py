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
TL.KIND = KIND (play.run gan)."""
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


def cam(S, TL, t, cast_x, z0=1.5, z1=1.68, wide=(1.25, 1.4), fy=700):
    lid = S['lid']; xs = {w: x for w, x in cast_x.items() if w in S['show']}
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
        life(S, TL, t, xs, lid, tsec, who)
    elif xs:
        avg = sum(xs.values())/len(xs); S['focus'] = (avg+sw[0], fy-30+sw[1]); S['zoom'] = max(1.0, _lerp(wide[0], wide[1], .5))
        life(S, TL, t, xs, None, 0, None)


def life(S, TL, t, xs, lid, tsec, who):
    """dung lac lu + nguoi noi buoc tien, nguoi nghe lui/nay khi nghe cau gat"""
    X = S.setdefault('x', {}); D = S['dy']
    ks, kl = (TL.KIND.get(lid, ('neutral', 'neutral')) if (lid and hasattr(TL, 'KIND')) else ('neutral', 'neutral'))
    avg = sum(xs.values())/len(xs) if xs else 960
    for w, x in xs.items():
        ph = (_h(w) % 628)/100.0; off = 5*math.sin(t*1.05+ph)+2*math.sin(t*2.3+ph*2)
        direction = 1 if avg >= x else -1
        if lid and w == who:
            off += direction*16*_ease(tsec/.25)                                       # buoc tien vao cuoc noi chuyen
            if ks in ('joy',): D[w] = D.get(w, 0)-9*abs(math.sin(t*9))                # vui: nay nay
        elif lid and ks in ('rage', 'panic', 'shock') and w != who:
            a = max(0.0, tsec)
            off -= direction*24*_ease(a/.18)*math.exp(-a*.7)                          # nguoi nghe giat lui
            if a < .4: D[w] = D.get(w, 0)-20*math.sin(math.pi*min(1, a/.4))          # nay len
        X[w] = X.get(w, x)+off
