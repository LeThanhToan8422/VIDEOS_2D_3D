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

cfg = dict(dir=HERE, ep='ep19', sc='scene06', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(honghai=dict(fn=honghai, x=200, R=100), minh=dict(fn=tang, x=430, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=620, R=122), satang=dict(fn=satang, x=790, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1060, R=118), wukong=dict(fn=wukong, x=1060, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=1340, R=125, kw=dict(rake=True)), bachlong=dict(fn=horse, x=1560, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l7', 'l9', 'l14', 'l15'])
    X.update(honghai=200, minh=430, trankha=620, satang=790, r001=1060, wukong=1060, bajie=1340, bachlong=1560)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.02, .02, .1, .15), cr.rectangle(0, 0, W, HH), cr.fill()))
    l5, l19 = SC['l5'][0], SC['l19'][0]
    S['base']['r001'] = dict(pose='tantrum', eyes='angry', mouth='flat'); S.setdefault('ckw', {})['r001'] = dict(core='red')
    S['base']['wukong'] = dict(pose='cheer', eyes='angry', mouth='vA'); D['wukong'] = -150
    S['base']['satang'] = dict(pose='point', eyes='angry', mouth='vA'); S['base']['bajie'] = dict(pose='point', eyes='angry', mouth='vA')
    if t >= l5-.2: S['show'].discard('bachlong'); S['items'].append((lambda cr, x, y, s, t=t, rr=ease(cl((t-l5+.2)/.8)): dragon_white(cr, 1100, 900, .85, t, rr), 0, 0, 1.0))
    if t >= l19: S['base']['r001'] = dict(pose='kneel', eyes='closed', mouth='flat'); S.setdefault('ckw', {})['r001'] = dict(core='off'); D['wukong'] = 0; X['wukong'] = 900; S['base']['wukong'] = dict(pose='stand'); S['base']['satang'] = dict(pose='stand'); S['base']['bajie'] = dict(pose='stand'); S['show'].add('bachlong'); X['bachlong'] = 1560
    if SC['l11'][0] <= t < l19: X['trankha'] = lerp(620, 860, ease(cl((t-SC['l11'][0])/.8)))
    if t >= l19: X['trankha'] = 860
    if SC['l14'][0] <= t < SC['l17'][0]: S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.5, .8, 1, .2+.1*math.sin(t*14)), cr.rectangle(0, 0, W, HH), cr.fill())); S['shake'] = 3
    if lid == 'l1': S['base']['honghai'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l2': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l3': S['base']['satang'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l8': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l10': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l11': S['base']['trankha'] = dict(pose='pray', eyes='open', mouth='flat')
    if lid == 'l12': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l13': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l16': S['base']['trankha'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l17': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l18': S['base']['trankha'] = dict(pose='headhold', eyes='shock', mouth='flat')
    if lid == 'l20': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='flat')
    if lid == 'l21': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l22': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='flat')
    if lid == 'l23': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l24': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='flat')
    if lid in ('l7', 'l9', 'l14', 'l15'): glitch(S, t, .4 if lid in ('l14', 'l15') else .25)
    if lid == 'l25': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l26': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l27': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l7': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['CẦN MÃ XÁC THỰC'], R=38, warn=True)
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['MÃ NGƯỜI ĐIỀU KHIỂN ĐẦU TIÊN'], R=38, warn=True)
    if lid == 'l14': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['AUTHORIZATION REQUEST', 'SECONDARY SUBJECT: TRAN KHA', 'ACCESS DENIED'], R=38, warn=True)
    if lid == 'l15': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ORIGINAL OPERATOR SIGNATURE:', 'MATCHED'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
