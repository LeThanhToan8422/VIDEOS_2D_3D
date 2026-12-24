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

cfg = dict(dir=HERE, ep='ep15proto', sc='scene05', bg='tich_loi', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(wukong=dict(fn=wukong, x=760, R=125, kw=dict(staff=False)), bachlong=dict(fn=horse, x=400, R=105, kw=dict(flip=True, saddle=False)), hacphong=dict(fn=hacphong, x=1380, R=125), impscout=dict(fn=imp, x=1120, R=100, kw=dict(club=False)), impboss=dict(fn=imp, x=1560, R=118, kw=dict(boss=True, club=True)), satang=dict(fn=satang, x=700, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=950, R=125, kw=dict(rake=True)), villager=dict(fn=villager, x=1180, R=80, kw=dict(shirt='#7A9A6A', hat=False)), minh=dict(fn=tang, x=700, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=920, R=118), honghai=dict(fn=honghai, x=1130, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
import action as AC, fightfx
A = fightfx.Fight(cast_R=dict(wukong=125, hacphong=125), by=('bachlong', 'impboss'))
A.start('wukong', 970); A.start('hacphong', 1480, 300)
A.weapon('wukong', 'staff', foe='hacphong'); A.weapon('hacphong', 'spear', foe='wukong')
BYS = ('bachlong', 'impboss')
def chest(x, up): return (x, 880-up-230)        # toa do nguc nhan vat o do cao up
# ============ 0) doi mat (0-5s): Ngo Khong di lai nhe, Hac Phong lo lung ============
A.move('wukong', 1.0, 2.4, 760, 700, 'io', pose='stand'); A.move('wukong', 2.6, 4.4, 700, 790, 'io', pose='stand')
# ============ 1) tieu yeu lao vao, Ngo Khong dam bay (5-7s) ============
A.move('impscout', 5.0, 5.7, 1750, 1180, 'out'); A.pose('impscout', 5.0, 5.9, 'dash_l')
A.pose('wukong', 5.55, 5.9, 'windup_r'); A.move('wukong', 5.9, 6.25, 790, 960, 'io'); A.pose('wukong', 6.25, 6.7, 'punch_r')
A.hit(6.3, 1090, 600, text='BỐP!', dirn=1, shake=12, flash=.25, freeze=.0, victim='impscout', react=BYS, debris=6, dust=True)
A.knock('impscout', 6.3, 7.0, 1180, 1750, h=140, spin=-1.1)
A.move('wukong', 6.7, 7.4, 960, 860, 'io', pose='stand')
# ============ 2) Hac Phong nhay vot len troi, ban dan, Ngo Khong ne nhao lon (6.9-9s) ============
A.path('hacphong', [(6.9, 1380, 0), (7.15, 1400, 160), (7.45, 1480, 300)], lean=.3)
A.pose('hacphong', 6.9, 7.5, 'flip'); A.pose('hacphong', 7.5, 9.35, 'cheer')
A.bolt(7.45, .5, chest(1480, 300), (930, 840)); A.hit(7.95, 930, 830, text=None, size=1.0, shake=12, flash=.2, freeze=0, dust=True, crack=True, debris=7, aberr=3, react=BYS)
A.bolt(7.85, .5, chest(1480, 300), (700, 840)); A.hit(8.35, 700, 830, text=None, size=1.0, shake=12, flash=.2, freeze=0, dust=True, crack=True, debris=7, aberr=3, react=BYS)
A.bolt(8.3, .55, chest(1480, 300), (900, 840)); A.hit(8.85, 900, 830, text=None, size=1.15, shake=14, flash=.25, freeze=0, dust=True, crack=True, debris=8, aberr=3, react=BYS)
A.path('wukong', [(7.55, 860, 0), (7.8, 750, 140), (8.05, 640, 0)], lean=.5); A.pose('wukong', 7.55, 8.05, 'flip')
A.path('wukong', [(8.15, 640, 0), (8.42, 860, 160), (8.7, 970, 0)], lean=.5); A.pose('wukong', 8.15, 8.7, 'flip')
A.cam(0, 1.0, (1000, 600), (1000, 600), 1.0, 1.0)
A.cam(1.0, 4.6, (1000, 600), (1020, 610), 1.0, 1.06, 'lin')
A.cam(4.9, 5.7, (1300, 640), (1150, 640), 1.08, 1.12)
A.cam(5.8, 6.3, (1000, 640), (1040, 640), 1.12, 1.25)
A.cam(6.6, 7.4, (1150, 620), (1100, 540), 1.15, 1.0)
A.cam(7.4, 9.0, (1100, 520), (980, 540), .92, .96, 'lin')
# ============ 3) KY NANG + BAY LEN TROI + DAI CHIEN TREN MAY + DA XUONG DAT ============
t_ = A.sky('wukong', 'hacphong', 8.95, dur=4.5)                        # -> ~13.5
t_ = A.skill_lightning('hacphong', 'wukong', t_+.15)                    # Hac Phong trieu set
t_ = A.skill_giant_staff('wukong', 'hacphong', t_+.2)                   # Ngo Khong phan don: Nhu Y Kim Co Bong
A.bars(14.8, 17.45, 1.0)
A.autocam(8.95, 17.6)
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    for w in list(X): S['base'][w] = dict(pose='stand')
    only(S, ('wukong', 'bachlong', 'hacphong', 'impscout', 'impboss'))
    X.update(wukong=760, bachlong=250, hacphong=1380, impscout=1750, impboss=1830)
    D['bachlong'] = -230
    S['base']['bachlong'] = dict(pose=walk(t, 4))
    S['base']['wukong'] = dict(eyes='angry', mouth='vA')
    S['base']['hacphong'] = dict(eyes='angry', mouth='vA')
    S['base']['impscout'] = dict(eyes='angry', mouth='vA')
    S['base']['impboss'] = dict(pose='cheer' if 4.5 < t < 11.4 else 'stand', eyes='angry', mouth='vA')
    S.setdefault('ckw', {})['hacphong'] = dict(glow=1.0 if t > 14.9 else .5)
    S['shake'] = 0
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.08, wide=(1.0, 1.05))
    if t < 5.0 or t > 7.1: S['show'].discard('impscout')
    A.apply(S, t)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
