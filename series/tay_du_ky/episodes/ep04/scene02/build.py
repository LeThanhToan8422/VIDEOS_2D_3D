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
import play, acting
from shared import *
from lines import LINES, KIND

def cl(x, a=0, b=1): return max(a, min(b, x))
def run_pose(t, r=9): return 'run_a' if int(t*r) % 2 == 0 else 'run_b'
def only(S, names): S['show'] = set(n for n in S['show'] if n in names)
def FALL(**k): return dict(pose='fall', eyes='x', mouth='vO', **k)

cfg = dict(dir=HERE, ep='ep04', sc='scene02', bg='riverbank', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=300, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=560, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=1000, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=1380, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l3': [('dive', 1.3)]}, head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l17', 'l18'])
    dv = SC['dive']; l5 = SC['l5']; l6 = SC['l6']; l7 = SC['l7']
    S['items'].append((lambda cr, x, y, s: None, 0, 0, 1))
    S['show'].discard('satang')
    def water_cover(a=.9, y=772):
        S['items'].append((lambda cr, x, y_, s, t=t: (ell(cr, 1150, 818, 200+math.sin(t*5)*8, 34), cr.set_source_rgba(.35, .75, .92, a), cr.fill_preserve(), cr.set_source_rgba(1, 1, 1, .85), cr.set_line_width(5), cr.stroke()), 0, 0, 1))
    if t < dv[0]:
        S['base']['bajie'] = dict(pose='stand') if lid not in ('l1',) else dict(pose='cheer')
    elif t < dv[1]:
        k = cl((t-dv[0])/(dv[1]-dv[0])); X['bajie'] = lerp(1000, 1150, ease(k)); D['bajie'] = -260*math.sin(min(1, k*1.25)*math.pi) if k < .8 else 0
        S['base']['bajie'] = dict(pose='fall') if k < .8 else dict(pose='stand')
        if k > .75: D['bajie'] = -85; water_cover(.9); S['items'].append((lambda cr, x, y, s, kk=(k-.75)/.25: splash2(cr, 1150, 790, kk, 1.2), 0, 0, 1))
        else: pass
    elif t < l6[0]:
        X['bajie'] = 1150; D['bajie'] = -85; water_cover(.92)
        S['base']['bajie'] = dict(pose='stand') if lid == 'l4' else dict(pose='tantrum')
        # big shadow gliding under the water
        sxx = lerp(1700, 1000, ease(cl((t-dv[1])/(l6[0]-dv[1]))))
        S['items'].append((lambda cr, x, y, s, sxx=sxx: (ell(cr, sxx, 800, 190, 34), cr.set_source_rgba(.05, .2, .35, .5), cr.fill()), 0, 0, 1))
        if lid == 'l5': S['shake'] = 6
    else:
        # Wukong smashes the water, Sa Tang walks out, Bat Gioi crawls ashore
        kk = cl((t-l6[0])/.8)
        if t < l6[0]+.9: water_cover(.92); S['items'].append((lambda cr, x, y, s, kk=cl((t-l6[0])/.7): splash2(cr, 1150, 800, kk, 1.6), 0, 0, 1)); S['items'].append((lambda cr, x, y, s, a=lerp(-1.3, .2, ease(kk)): staff_big(cr, x, y, s, a, .9), 760, 880, 1.0)); S['shake'] = 12*(1-kk)
        S['base']['bajie'] = dict(pose='kneel', sweat=1) if t > l6[0] else dict(pose='stand')
        X['bajie'] = lerp(1150, 960, ease(cl((t-l6[0]-.5)/1.2)))
        if t >= l6[1]-.2: S['show'].add('satang'); X['satang'] = lerp(1160, 1390, ease(cl((t-l6[1]+.2)/1.3))); S['base']['satang'] = dict(pose=walk(t, 6) if t < l6[1]+1.1 else 'stand')
        if t >= l6[1]-.2 and t < l6[1]+1.2: S['items'].append((lambda cr, x, y, s, kk=cl((t-l6[1]+.2)/1.2): splash2(cr, 1160, 830, kk, 1.0), 0, 0, 1))
    if lid in ('l8', 'l9', 'l10', 'l11', 'l13', 'l15'): S['base']['bajie'] = dict(pose='kneel', sweat=1)
    if lid is None and t > l7[0]: S['base']['bajie'] = dict(pose='kneel', sweat=1)
    cam(S, TL, t, {'minh': 300, 'wukong': 560, 'bajie': 1000, 'satang': 1390}, wide=(1.1, 1.2))
    if t < dv[1]: S['zoom'] = 1.2; S['focus'] = (900, 650)
    if lid in ('l4', 'l5'): S['zoom'] = 1.35; S['focus'] = (1050, 700)
    if lid == 'l17': S['zoom'] = 1.2; S['focus'] = (900, 660)
    if lid in ('l17', 'l18'):
        glitch(S, t, .6)
        panel(S, 360, 40, 1200, 360, 'QUÉT DANH TÍNH', ['Tên: ???', 'Cấp bậc: [DỮ LIỆU BỊ XÓA]', 'Trạng thái: PHONG TỎA'], R=38, warn=True)
        S['zoom'] = 1.1; S['focus'] = (900, 640)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
