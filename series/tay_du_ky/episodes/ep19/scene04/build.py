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

cfg = dict(dir=HERE, ep='ep19', sc='scene04', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=370, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=540, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=700, R=100), minh=dict(fn=tang, x=880, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1050, R=122), r001=dict(fn=robot, x=1220, R=118), wukong=dict(fn=wukong, x=1480, R=125, kw=dict(staff=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l9', 'l11', 'l13', 'l15', 'l19', 'l21'])
    X.update(satang=200, bachlong=370, bajie=540, honghai=700, minh=880, trankha=1050, r001=1220, wukong=1480)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.02, .02, .1, .22), cr.rectangle(0, 0, W, HH), cr.fill()))
    S['base']['r001'] = dict(pose='kneel', eyes='closed', mouth='flat'); S.setdefault('ckw', {})['r001'] = dict(core='off')
    l15, l16, l17, l18 = SC['l15'][0], SC['l16'][0], SC['l17'][0], SC['l18'][0]
    S['items'].append((lambda cr, x, y, s, t=t: circuit_gadget(cr, x, y, s, .5+.4*math.sin(t*6) if t > SC['l14'][0] else 0), 1400, 905, 1.2))
    if t >= l16-.2 and t < l17+1.0: S['screen'].append(lambda cr, t=t: silhouette(cr, 1780, 900, 480, .8*max(0, 1-(t-l17)/1.0)))
    if l16 <= t < l16+.3: S['flash'] = max(S.get('flash', 0), .6*(1-(t-l16)/.3))
    if l17 <= t < l18+.6: X['wukong'] = lerp(1480, 1760, ease(cl((t-l17)/.8)))
    if t >= l18+.6: X['wukong'] = 1760
    if l18 <= t < l18+.7: S['items'].append((lambda cr, x, y, s, t=t, k=(t-l18)/.7: fireball(cr, 760+k*1000, 760, 1.0+.3*k, t), 0, 0, 1.0))
    if lid == 'l1': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l2': S['base']['minh'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l5': S['base']['wukong'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l7': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l8': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l10': S['base']['minh'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l14': S['base']['minh'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l16': S['base']['minh'] = dict(pose='point', eyes='smug', mouth='grin')
    if lid == 'l17': S['base']['wukong'] = dict(pose='run_a', eyes='angry', mouth='vA')
    if lid == 'l18': S['base']['honghai'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l20': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l21': S['base']['minh'] = dict(pose='stand', eyes='shock', mouth='flat')
    if lid in ('l9', 'l11', 'l13', 'l15', 'l19', 'l21'): glitch(S, t, .35 if lid != 'l15' else .6)
    if lid == 'l22': S['base']['bajie'] = dict(pose='headhold', eyes='shock', mouth='vO')
    if lid == 'l23': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l24': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['TỌA ĐỘ GIẢ CÓ THỂ', 'BỊ TRUYỀN RA NGOÀI'], R=38, warn=True)
    if lid == 'l11': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['ĐÁNH GIÁ CHIẾN THUẬT:', 'CÓ RỦI RO'], R=38, warn=True)
    if lid == 'l15': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['ACCESS REQUEST DETECTED'], R=38, warn=True)
    if lid == 'l19': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['DẤU VẾT: THIẾT BỊ NỘI BỘ'], R=38, warn=True)
    if lid == 'l21': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['TÍN HIỆU TỪ MỘT THIẾT BỊ', 'THUỘC NHÓM'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
