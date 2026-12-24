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

cfg = dict(dir=HERE, ep='ep07', sc='scene02', bg='forest', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=160, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=390, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=620, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=850, R=125, kw=dict(staff=True)), granny=dict(fn=villager, x=1180, R=112, kw=dict(shirt='#6A5A9A', granny=True, hat=False)), bachlong=dict(fn=horse, x=1500, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l17'])
    X.update(satang=160, bajie=390, wukong=620, minh=850, granny=1180, bachlong=1500)
    for w in ('satang', 'bajie', 'wukong', 'minh', 'granny', 'bachlong'): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross')
    if lid in ('l1', 'l3', 'l5', 'l14'): S['base']['minh'] = dict(pose='point', eyes='open', mouth='smile')
    if lid in ('l2', 'l4', 'l6', 'l13', 'l15'): S['base']['granny'] = dict(pose='stand', eyes='open', mouth='frown', brow=(.2, -.5)) if lid != 'l6' else dict(pose='stand', eyes='smug', mouth='smirk')
    if lid in ('l7', 'l9'): S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin') if lid == 'l7' else dict(pose='tantrum', sweat=1)
    if lid in ('l8',): S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid in ('l10',): S['base']['minh'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid in ('l11', 'l12'):
        X['wukong'] = lerp(620, 740, ease(cl((t-SC['l11'][1]+.2)/.4))) if lid == 'l12' else 620
        S['base']['wukong'] = dict(pose='stand', eyes='shock', mouth='vO') if lid == 'l11' else dict(pose='hips', eyes='angry', mouth='vA')
        if lid == 'l11': S['base']['granny'] = dict(pose='point', eyes='open', mouth='smile')
    if lid in ('l12', 'l13'): X['wukong'] = 740
    if t >= SC['l13'][1]: X['wukong'] = 740
    if lid == 'l13': S['base']['granny'] = dict(pose='shrug', sweat=1, eyes='open', mouth='vO')
    if lid == 'l17': panel(S, 340, 40, 1240, 400, 'QUÉT ĐỐI TƯỢNG', ['HÌNH THÁI: BÀ CỤ', 'SINH HỌC: KHÔNG KHỚP', 'NGHI VẤN: BIẾN HÓA'], R=38, warn=True); S['zoom'] = 1.05; S['focus'] = (900, 650)
    if lid in ('l18', 'l19'): S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='smirk') if lid == 'l18' else S['base']['minh']
    if lid == 'l19': S['base']['bachlong'] = dict(pose='stand', mouth='smirk')
    if lid == 'l20': S['base']['granny'] = dict(pose='stand', eyes='open', mouth='frown', brow=(.2, -.6))
    if lid in ('l21', 'l23'): S['base']['minh'] = dict(pose='cheer', eyes='happy', mouth='grin') if lid == 'l21' else dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l22': S['base']['wukong'] = dict(pose='shrug', eyes='dots', mouth='frown')
    if lid == 'l24': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    wx = {'satang': 160, 'bajie': 390, 'wukong': X['wukong'], 'minh': 850, 'granny': 1180, 'bachlong': 1450}
    cam(S, TL, t, wx, z0=1.1, z1=1.25, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
