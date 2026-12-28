import sys, pathlib, math
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np, cairo
import lighting
from stage import *
from characters import *
from bg import H, rrect, ell, fs, poly
from dialogue import lerp, ease, walk
import play, acting, fightfx
sys.path.insert(0, str(HERE.parents[1])); import fights
from shared import *
from lines import LINES, KIND

def cl(x, a=0, b=1): return max(a, min(b, x))
def run_pose(t, r=9): return 'run_a' if int(t*r) % 2 == 0 else 'run_b'
def only(S, names): S['show'] = set(n for n in S['show'] if n in names)
def FALL(**k): return dict(pose='fall', eyes='x', mouth='vO', **k)

cfg = dict(dir=HERE, ep='ep04', sc='scene03', bg='riverbank', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=330, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=570, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=790, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=1280, R=125, kw=dict(staff=True)), wimp=dict(fn=naga, x=1700, R=112, kw=dict(spear=False)), wimp2=dict(fn=naga, x=1800, R=112, kw=dict(spear=False)), wimp3=dict(fn=naga, x=1900, R=112, kw=dict(spear=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l11', 'l12'])
    X.update(satang=1280); l4 = SC['l4'][0]; l11 = SC['l11'][0]
    for k in ('wimp', 'wimp2', 'wimp3'): X.setdefault(k, 1700)
    if t < l4-.4:
        for k in ('wimp', 'wimp2', 'wimp3'): S['show'].discard(k)
    else:
        jt = cl((t-l4+.4)/.9)
        for i, k in enumerate(('wimp', 'wimp2', 'wimp3')):
            X[k] = lerp(1250+i*130, 1700+i*110, ease(jt)) if t < l11 else X[k]; D[k] = -240*math.sin(min(1, jt)*math.pi) if jt < 1 else 0; S['base'][k] = dict(pose='fall') if jt < 1 else dict(pose='stand')
    # first strike: imp charges at Sa Tang and is thrown back by the golden barrier (l6-l7)
    if SC['l6'][0] <= t < l11:
        k = cl((t-SC['l6'][0]+.2)/1.2)
        if k < .5: X['wimp'] = lerp(1700, 1450, ease(k*2)); S['base']['wimp'] = dict(pose=run_pose(t, 10))
        else:
            kk = (k-.5)*2; X['wimp'] = lerp(1450, 1850, ease(kk)); D['wimp'] = -140*math.sin(min(1, kk)*math.pi); S['base']['wimp'] = FALL()
        if .45 < k < .9: S['items'].append((lambda cr, x, y, s, a=1-abs(k-.65)*3: shield_ring(cr, 1280, 880, max(0, a), t, 220), 0, 0, 1)); S['flash'] = .25
    # second strike: imp2 hits Sa Tang's shoulder; Sa Tang slams the staff (l10 -> l11)
    if SC['l10'][0] <= t < l11:
        k = cl((t-SC['l10'][0])/(l11-SC['l10'][0])); X['wimp2'] = lerp(1800, 1420, ease(k)); S['base']['wimp2'] = dict(pose=run_pose(t, 10))
    if t >= l11:
        ks = cl((t-l11)/.5)
        for i, k in enumerate(('wimp', 'wimp2', 'wimp3')):
            X[k] = lerp(1700, 2400, ease(cl((t-l11-.1)/1.2))); D[k] = -160*math.sin(min(1, cl((t-l11)/.7))*math.pi); S['base'][k] = FALL() if t < l11+.9 else dict(pose=run_pose(t, 10))
            if t > l11+1.5: S['show'].discard(k)
        S['base']['satang'] = dict(pose='point')
        S['items'].append((lambda cr, x, y, s, ks=ks: crack(cr, 1280, 925, 1.3, ks), 0, 0, 1))
        if t < l11+.8: S['shake'] = 16*(1-(t-l11)/.8); S['flash'] = max(0, .5-(t-l11)*1.4)
        S['items'].append((lambda cr, x, y, s, ks=ks: staff_big(cr, x, y, s, 0, .55), 1355, 890, 1.0)) if False else None
    if lid in ('l11', 'l12', 'l13', 'l14') or t > SC['l12'][0]:
        S['items'].append((lambda cr, x, y, s, t=t, k=ease(cl((t-l11-.6)/.7)): holo_war(cr, 960, 350, 1.15, t, k), 0, 0, 1))
        glitch(S, t, .3) if lid == 'l12' else None
    cam(S, TL, t, {'minh': 330, 'wukong': 570, 'bajie': 790, 'satang': 1280, 'wimp': X.get('wimp', 1700)}, z0=1.35, z1=1.5, wide=(1.1, 1.2))
    if lid is None: S['zoom'] = 1.1; S['focus'] = (1000, 650)
    if lid in ('l11', 'l12', 'l13', 'l14'): S['zoom'] = 1.05; S['focus'] = (960, 600)
    if lid == 'l8': S['base']['bajie'] = dict(pose='cheer')
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    fightfx.hook(S, t, TL, fights.ep04_s3)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
