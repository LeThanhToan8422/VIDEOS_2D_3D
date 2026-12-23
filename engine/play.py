"""Data-driven dialogue scene renderer (Timeline + acting). A scene file builds a cfg and calls play.run(cfg).

cfg keys: dir (scene folder), sc ('scene04'), bg, feet, cast {who: dict(fn,x,R,kw,pose,dy,orb)}, KIND {lid:(speaker_kind, listener_kind)},
 LINES, beats_after, head, tail, stage(S,t,TL,u)->None  (hook edits S), title (optional corner caption text)
S keys (defaults): zoom, focus, show(set of who), base{who: dict(pose,eyes,mouth,brow,sweat)}, items[(fn,x,y,s)] world overlays drawn over chars,
 screen[fn(cr)] screen overlays, flash, fade, shake, orb (0..1), no_fx(set of who)
"""
import sys, pathlib, math, json, os, random
import numpy as np, cv2, cairo
from PIL import Image
import paths
from stage import *
import acting
from dialogue import Timeline, lerp, ease, clampf, walk
FPS = 24


def run(cfg):
    HERE = pathlib.Path(cfg['dir']); AUD = str(HERE/'audio'); FR = str(paths.work('ep01', cfg['sc'], 'frames'))
    LINES = cfg['LINES']; KIND = cfg['KIND']; cast = cfg['cast']
    DUR = json.load(open(AUD+'/dur.json'))
    TL = Timeline(LINES, DUR, AUD, beats_after=cfg.get('beats_after'), head=cfg.get('head', [('open', 1.2)]), tail=cfg.get('tail', [('end', 1.4)]), prefix=cfg.get('prefix', ''))
    S_ = TL.SCHED; END_T = TL.END_T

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
            return e
        chars = []
        for who, c in cast.items():
            if c.get('orb'):
                if S['orb'] > .02:
                    eo = dict(mouth='talk', mop=.3+.4*env) if (speaker == 'sys' and speaking) else dict(mouth='flat')
                    chars.insert(0, (c['fn'], c['x'], 85*S['orb'], eo, dict(_dy=-330+math.sin(t*3)*14, _ns=True)))
                continue
            if who not in S['show']: continue
            kw = dict(c.get('kw', {}));
            if S['dy'].get(who) or c.get('dy'): kw['_dy'] = S['dy'].get(who, 0)+c.get('dy', 0)
            chars.append((c['fn'], S.get('x', {}).get(who, c['x']), c['R'], act(who), kw))
        z = S['zoom']*punch; fc = clampf(z, S['focus'])
        acc = shot(cfg['bg'], chars, z, fc, feet=cfg['feet'])
        if shake:
            r = random.Random(int(t*FPS)); acc = cv2.warpAffine(acc, np.array([[1, 0, r.uniform(-1, 1)*shake], [0, 1, r.uniform(-1, 1)*shake]], np.float32), (W, HH), borderMode=cv2.BORDER_REFLECT)
        items = list(S['items'])
        for who, fx in fxs.items():
            if not fx or who not in S['show']: continue
            if not ((speaker == who) or (kl and kl not in ('neutral', 'sys'))): continue
            c = cast[who]; hy = cfg['feet']-2.5*c['R']+S['dy'].get(who, 0); sc = c['R']/125
            for k in fx: items.append((lambda cr, x, y, s, k=k: acting.fx_draw(cr, k, x, y, s, t), S.get('x', {}).get(who, c['x']), hy, sc))
        if items: acc = acting.blend(acc, acting.overlay_world(items, z, fc))
        for fn in S['screen']: acc = acting.blend(acc, acting.screen_layer(fn))
        if S['flash']: acc = acc*(1-S['flash'])+S['flash']
        si = TL.sub_image(t)
        if si is not None: acc = acc*(1-si[..., 3:4])+si[..., :3]*si[..., 3:4]
        if t < .4: acc = acc*ease(t/.4)
        if S['fade']: acc = acc*(1-S['fade'])
        return np.clip(acc, 0, 1)

    global _FRAME, _FR
    _FRAME = frame; _FR = FR
    ns = dict(TL=TL, S_=S_, END_T=END_T, frame=frame, render=render)
    return ns


_FRAME = None; _FR = None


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
        with Pool(10) as p:
            for k in p.imap_unordered(render, range(a, min(b, N)), chunksize=4): pass
