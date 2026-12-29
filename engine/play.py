"""Data-driven dialogue scene renderer (Timeline + acting). A scene file builds a cfg and calls play.run(cfg).

cfg keys: dir (scene folder), sc ('scene04'), bg, feet, cast {who: dict(fn,x,R,kw,pose,dy,orb)}, KIND {lid:(speaker_kind, listener_kind)},
 LINES, beats_after, head, tail, stage(S,t,TL,u)->None  (hook edits S), title (optional corner caption text)
S keys (defaults): bg (override), zoom, focus, show(set of who), base{who: dict(pose,eyes,mouth,brow,sweat)}, items[(fn,x,y,s)] world overlays drawn over chars,
 screen[fn(cr)] screen overlays, flash, fade, shake, orb (0..1), no_fx(set of who),
 ex{who: dict(sx,sy,tilt,eyes..)} (override expr), ghosts{who: [(dx, alpha)]}, rblur (wx, wy, amt), aberr (px)  - see engine/action.py
"""
import sys, pathlib, math, json, os, random
import groupshot
import numpy as np, cv2, cairo
from PIL import Image
import paths
from stage import *
import acting, action, director, envfx
from dialogue import Timeline, lerp, ease, clampf, walk
FPS = 24


def run(cfg):
    HERE = pathlib.Path(cfg['dir']); AUD = str(HERE/'audio'); FR = str(paths.work(cfg.get('ep', 'ep01'), cfg['sc'], 'frames'))
    LINES = cfg['LINES']; KIND = cfg['KIND']; cast = cfg['cast']
    DUR = json.load(open(AUD+'/dur.json'))
    TL = Timeline(LINES, DUR, AUD, beats_after=cfg.get('beats_after'), head=cfg.get('head', [('open', 1.2)]), tail=cfg.get('tail', [('end', 1.4)]), prefix=cfg.get('prefix', ''))
    S_ = TL.SCHED; END_T = TL.END_T
    if groupshot.suits(HERE): groupshot.enable()                    # canh dong nguoi: cat nhom 3 thay vi dan hang ngang
    TL.KIND = KIND; TL.CAST = cast; TL.FEET = cfg['feet']   # director.py doc loai cam xuc tung cau va be ngang nhan vat

    def default_state(t):
        lid = TL.cur_line(t)
        S = dict(lid=lid, zoom=1.2, focus=(960, 620), show=set(w for w, c in cast.items() if not c.get('orb')), base={w: dict(pose=c.get('pose', 'stand')) for w, c in cast.items()},
                 items=[], screen=[], flash=0, fade=0, shake=0, orb=0, no_fx=set(), dy={})
        if lid:
            who = TL.LINFO[lid][0]; uu = TL.u_of(lid, t)
            if who in cast and who in S['show']: S['zoom'] = lerp(1.5, 1.7, uu); S['focus'] = (cast[who]['x'], 700)
            elif who == 'sys' and 'sys' in cast:
                xs = [c['x'] for w, c in cast.items() if not c.get('orb')]; S['zoom'] = lerp(1.25, 1.4, uu); S['focus'] = (sum(xs)/len(xs), 680)
            else:
                xs = [c['x'] for w, c in cast.items() if not c.get('orb')]; S['zoom'] = lerp(1.15, 1.25, uu); S['focus'] = (sum(xs)/len(xs), 650)
        return S

    def frame(t):
        S = default_state(t); cfg['stage'](S, t, TL, lambda k: TL.u_of(k, t)) if cfg.get('stage') else None
        if cfg.get('env', True): envfx.apply(S, t, S.get('bg', cfg['bg']))
        lid = S['lid']; speaker = TL.LINFO[lid][0] if lid else None; speaking = TL.talking(lid, t) if lid else False
        env = TL.env_at(t, lid); widx = TL.word_idx(t, lid); ks, kl = KIND[lid] if lid else (None, None)
        shake = S['shake']; punch = 1.0; fxs = {}
        def act(who):
            nonlocal shake, punch
            base = dict(S['base'].get(who, {})); isspk = speaker == who and speaking
            kind = ks if speaker == who else kl
            if kind is None or kind == 'sys': kind = 'neutral'
            if kind != 'neutral':
                for k in ('eyes', 'brow', 'sweat'):
                    if not (k == 'eyes' and base.get('eyes') in ('dots', 'closed', 'x', 'happy')): base.pop(k, None)
            e, fx, sk, pu = acting.perform(kind, t, isspk, env if speaker == who else 0, base, widx)
            if speaker == who and lid:
                e = TL.ex(t, lid, who, e); shake = max(shake, sk if isspk else 0); punch += pu*math.exp(-(t-S_[lid][0])*7)
            else:
                m = base.get('mouth', 'flat'); e['mouth'] = m if m != 'flat' else (e['mouth'] if e.get('mouth') in ('smirk', 'grin', 'smile', 'frown', 'o') else 'flat')
            e['eyes'] = e.get('eyes', 'open') if e.get('eyes') not in ('open', 'angry') else __import__('anim').eyes_at(TL.BLINK, t, e['eyes'])
            if who not in S['no_fx']: fxs[who] = fx
            e.update(S.get('ex', {}).get(who, {}))   # stage hook: squash/stretch, tilt, eyes (action.py)
            return e
        chars = []
        for who, c in cast.items():
            if c.get('orb'):
                if S['orb'] > .02:
                    eo = dict(mouth='talk', mop=.3+.4*env) if (speaker == 'sys' and speaking) else dict(mouth='flat')
                    chars.insert(0, (c['fn'], c['x'], 105*(.8+.2*S['orb']), eo, dict(_dy=c.get('orb_dy', -330)+math.sin(t*3)*14, _ns=True, _alpha=min(1.0, 2*S['orb'])), -5))
                continue
            if who not in S['show']: continue
            kw = dict(c.get('kw', {})); kw.update(S.get('ckw', {}).get(who, {}))
            if S['dy'].get(who) or c.get('dy'): kw['_dy'] = S['dy'].get(who, 0)+c.get('dy', 0)
            _e = act(who); _x = S.get('x', {}).get(who, c['x'])
            lift = S.get('lift', {}).get(who, 0)                        # hang sau dung cao hon (groupshot)
            if lift: kw['_dy'] = kw.get('_dy', 0)+lift; kw['_gy'] = lift
            for g_ in S.get('ghosts', {}).get(who, []): chars.append((c['fn'], _x+g_[0], c['R']*S.get('rs', {}).get(who, 1.0), dict(_e), dict(kw, _alpha=g_[1], _dy=kw.get('_dy', 0)+(g_[2] if len(g_) > 2 else 0)), S.get('depth', {}).get(who, 0)-.01))   # bong mo khi lao nhanh
            chars.append((c['fn'], _x, c['R']*S.get('rs', {}).get(who, 1.0), _e, kw, S.get('depth', {}).get(who, 0)))
        chars = [(c[0], c[1], c[2], c[3], c[4]) for c in sorted(chars, key=lambda c: (c[5] if len(c) > 5 else 0))]   # ve tu xa den gan theo S['depth'] (sort on dinh)
        z = S['zoom']*punch; sky = S.get('sky'); fc = (min(max(S['focus'][0], W/2/z), W-W/2/z) if z >= 1 else min(max(S['focus'][0], 0), 1920), min(S['focus'][1], HH-HH/2/z)) if sky else clampf(z, S['focus'])   # tren troi: chi khoa truc x (y tu do)
        bgimg = None
        if sky:    # the gioi mo rong len troi: nen goc truot xuong, troi + may cuon theo do cao (action.sky_world)
            bgn = S.get('bg', cfg['bg'])
            if bgn not in _SKYG: _SKYG[bgn] = shot(bgn, [], 1.0, (960, 540), feet=cfg['feet'])
            bgimg = action.sky_world(_SKYG[bgn], fc, z, t)
        acc = shot(S.get('bg', cfg['bg']), chars, z, fc, feet=cfg['feet'], bgimg=bgimg)
        if shake:
            r = random.Random(int(t*FPS)); acc = cv2.warpAffine(acc, np.array([[1, 0, r.uniform(-1, 1)*shake], [0, 1, r.uniform(-1, 1)*shake]], np.float32), (W, HH), borderMode=cv2.BORDER_REFLECT)
        if S.get('rblur'): acc = action.radial_blur(acc, (S['rblur'][0]-fc[0])*z+W/2, (S['rblur'][1]-fc[1])*z+HH/2, S['rblur'][2])
        if S.get('aberr'): acc = action.chroma(acc, S['aberr'])
        items = list(S['items'])
        for who, fx in fxs.items():
            if not fx or who not in S['show'] or cast[who]['fn'].__name__ == 'horse': continue   # ngua: bieu tuong de len dau, bo
            if not ((speaker == who) or (kl and kl not in ('neutral', 'sys'))): continue
            c = cast[who]; rs_ = S.get('rs', {}).get(who, 1.0); hy = cfg['feet']-2.5*c['R']*rs_+S['dy'].get(who, 0)+S.get('lift', {}).get(who, 0); sc = c['R']*rs_/125
            tl_ = (t-S_[lid][0]) if lid else 9.0
            for k in fx:
                if k == 'gloom' and c['fn'].__name__ in HATTED: continue   # vach u ru ve tren dinh dau: de len mu
                win = TRANSIENT.get(k)
                if win is not None:
                    if tl_ > win: continue
                    ks_ = min(1.0, tl_/.14, (win-tl_)/.22)
                    if ks_ <= .02: continue
                else: ks_ = 1.0
                ex_, ey_ = 0, 0
                if c['fn'].__name__ == 'wukong':           # mu co long vu: day dau ?/! ra canh dau cho khoi de len mu
                    if k == 'question': ex_, ey_ = -.75*c['R'], .35*c['R']
                    elif k == 'exclaim': ex_, ey_ = .65*c['R'], .35*c['R']
                items.append((lambda cr, x, y, s, k=k: acting.fx_draw(cr, k, x, y, s, t), S.get('x', {}).get(who, c['x'])+ex_, hy+ey_, sc*ks_))
        if items: acc = acting.blend(acc, acting.overlay_world(items, z, fc))
        for fn in S['screen']: acc = acting.blend(acc, acting.screen_layer(fn))
        if S['flash']: acc = acc*(1-S['flash'])+S['flash']
        if S.get('roll'):   # may nghieng nhe (dutch) o cau gat
            M = cv2.getRotationMatrix2D((W/2, HH/2), S['roll'], 1+abs(S['roll'])*.016); acc = cv2.warpAffine(acc, M, (W, HH), borderMode=cv2.BORDER_REFLECT)
        si = TL.sub_image(t)
        if si is not None and (lid or acc.max() > .03): acc = acc*(1-si[..., 3:4])+si[..., :3]*si[..., 3:4]    # đuôi phụ đề không nán lại trên khung chuyển đen
        _first = cfg['sc'] == 'scene01'; _last = cfg['sc'] == 'scene08' or cfg.get('keep_fade')
        if t < .4 and _first: acc = acc*ease(t/.4)                    # chi dau tap moi mo tu den
        if S['fade'] and _last: acc = acc*(1-S['fade'])                # chi cuoi tap moi tat dan; cac canh giua chuyen canh bang xfade (finalize_ep)
        return np.clip(acc, 0, 1)

    global _FRAME, _FR
    _FRAME = frame; _FR = FR
    def bg_at(t):
        S = default_state(t)
        if cfg.get('stage'): cfg['stage'](S, t, TL, lambda k: TL.u_of(k, t))
        return S.get('bg', cfg['bg'])
    ns = dict(TL=TL, S_=S_, END_T=END_T, frame=frame, render=render, bg_at=bg_at, KIND=KIND)
    return ns


_FRAME = None; _FR = None; _SKYG = {}
HATTED = {'wukong', 'tbkt', 'ngochoang', 'thienvuong', 'quanam', 'nhilang', 'satang'}
TRANSIENT = dict(question=1.5, exclaim=1.3, burst=1.0, sparkle=2.2, gloom=2.4)   # bieu tuong cam xuc chi hien dau cau (khong dinh tren dau suot canh)


def render(i):
    if os.path.exists(f'{_FR}/{i:05d}.png') and os.path.getsize(f'{_FR}/{i:05d}.png') > 5000: return i  # resume
    f = _FRAME(i/FPS); Image.fromarray((f*255).astype(np.uint8)).save(f'{_FR}/{i:05d}.png'); return i


def main(ns):
    TL, S_, END_T, render = ns['TL'], ns['S_'], ns['END_T'], ns['render']
    FR = None; N = int(END_T*FPS)
    if sys.argv[1] == 'info': print(END_T, N, {k: tuple(round(x, 1) for x in v[:2]) for k, v in S_.items() if v[2] == 'beat'})
    elif sys.argv[1] == 'test':
        for tt in sys.argv[2:]: render(int(float(tt)*FPS))
    else:
        from multiprocessing import Pool
        a, b = int(sys.argv[1]), int(sys.argv[2])
        import ctypes
        class _M(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong), ('tpf', ctypes.c_ulonglong), ('apf', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('x', ctypes.c_ulonglong)]
        m = _M(); m.l = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        nproc = int(os.environ.get('TDK_POOL', max(3, min(10, int(m.ap/2**30/0.45)))))  # ~0.45 GB/tien trinh: tranh het RAM khi may dang ban
        try: nproc = max(2, min(nproc, int((paths.WORK.parent/'pool.txt').read_text())))   # guard.py giam khi render lam can RAM
        except (OSError, ValueError): pass
        print('pool', nproc, 'free GB', round(m.ap/2**30, 1), flush=True)
        with Pool(nproc) as p:
            for k in p.imap_unordered(render, range(a, min(b, N)), chunksize=4): pass
