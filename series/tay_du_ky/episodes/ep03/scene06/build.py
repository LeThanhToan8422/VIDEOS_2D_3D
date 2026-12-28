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

cfg = dict(dir=HERE, ep='ep03', sc='scene06', bg='village', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=480, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=760, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=980, R=125, kw=dict(rake=True)), sys=dict(fn=system_orb, x=650, R=125, orb=True), imp1=dict(fn=imp, x=1700, R=112, kw=dict(club=True)), imp2=dict(fn=imp, x=1790, R=112, kw=dict(club=True)), imp3=dict(fn=imp, x=1900, R=112, kw=dict(club=True)), impboss=dict(fn=imp, x=1500, R=130, kw=dict(boss=True))),
  beats_after={'l19': [('smash', 6.0)]}, head=[('clash', 8.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l13'])
    sm = SC['smash'][0]; smE = SC['smash'][1]; wx0 = 760
    S['items'].append((hay, 1760, 880, 1.25))
    S['items'].append((lambda cr, x, y, s: jar(cr, x, y, s, 0), 1060, 880, 1.0))
    X.update(wukong=wx0)
    if t < SC['l1'][0]:
        u0 = t/(SC['clash'][1]-SC['clash'][0])
        for key, xs, dly in (('imp1', 2000, 0), ('imp2', 2100, .06), ('imp3', 1900, .12)):
            k = cl(u0/.36-dly)
            X[key] = lerp(xs, 1150, ease(k)); S['base'][key] = dict(pose=run_pose(t, 10)) if k < 1 else dict(pose='stand')
        if u0 >= .38:
            for key, x1, d0, hh in (('imp1', 1760, 0, 320), ('imp2', 1800, .04, 280), ('imp3', 1420, .02, 120)):
                kk = cl((u0-.4-d0)/.28); X[key] = lerp(1150, x1, ease(kk)); D[key] = -hh*math.sin(kk*math.pi); S['base'][key] = FALL()
            S['shake'] = 10*max(0, 1-(u0-.4)/.3)
            sa = lerp(-1.3, 1.3, ease(cl((u0-.38)/.2))); S['items'].append((lambda cr, x, y, s, a=sa: staff_big(cr, x, y, s, a, .9), wx0+60, 800, 1.0)); S['base']['wukong'] = dict(pose='tantrum')
            if .38 < u0 < .62: caption(S, 'KENG!', y=300, size=96 if u0 < .5 else 80)
        S['zoom'] = 1.2; S['focus'] = (1100, 660)
    else:
        S['zoom'] = 1.3; S['focus'] = (960, 680)
        X.update(imp1=1760, imp2=1800, imp3=1420)
        for key in ('imp1', 'imp2', 'imp3'): S['base'][key] = dict(pose='fall', eyes='dots', mouth='vO', sweat=1)
    if t >= SC['l1'][0] and t < sm:
        cam(S, TL, t, {'minh': 480, 'wukong': wx0, 'bajie': 980}, z0=1.4, z1=1.55, wide=(1.15, 1.3))
        if n in (1, 2, 3, 4, 5): S['zoom'] = 1.35; S['focus'] = (870, 690)
    if lid in ('l6', 'l7', 'l8'):
        k = TL.u_of(lid, t) if lid == 'l6' else 1.0; kk = cl(((n-6)+k)/3.0)
        X['minh'] = lerp(700, 380, kk) if lid != 'l8' else 380; X['imp2'] = lerp(1100, 470, kk) if lid != 'l8' else 470
        S['base']['minh'] = dict(pose=run_pose(t, 10)) if lid != 'l8' else FALL(sweat=1); S['base']['imp2'] = dict(pose=run_pose(t+.1, 10)) if lid != 'l8' else dict(pose='stand')
        D['imp2'] = 0; D['minh'] = 0; S['zoom'] = 1.25; S['focus'] = (760, 680)
    if SC['l9'][0] <= t < sm:
        k9 = cl((t-SC['l9'][0])/.7)
        if k9 < 1: S['items'].append((lambda cr, x, y, s, k=k9: talisman(cr, lerp(1450, wx0, k), lerp(640, 760, k), 1.3, k*9), 0, 0, 1))
        else: S['items'].append((lambda cr, x, y, s, t=t: dark_hands(cr, wx0, 880, 1.2, cl((t-SC['l9'][0]-.7)/.5), t), 0, 0, 1))
        S['base']['wukong'] = dict(pose='tantrum'); X['minh'] = 480; X['imp2'] = 1790; D['imp2'] = 0; D['minh'] = 0
        S['base']['minh'] = dict(pose='stand'); S['base']['imp2'] = dict(pose='fall', eyes='dots', mouth='vO')
        if n in (9, 10, 12): S['zoom'] = 1.3
        if lid in ('l10', 'l11'): S['shake'] = 6
        if lid == 'l11': X['bajie'] = lerp(980, 840, ease(cl(TL.u_of(lid, t)*3))); S['base']['bajie'] = dict(pose='fall', eyes='dots', mouth='vO')
        if n >= 12: X['bajie'] = 840; S['base']['bajie'] = dict(pose='stand', sweat=1)
        if lid == 'l13': panel(S, 300, 40, 1320, 420, 'PHÁT HIỆN PHÁP KHÍ', ['Loại: Hắc Phược Phù', 'Tác dụng: hạn chế vận động', 'Điểm yếu: cần vật dẫn kết nối'], R=40); S['zoom'] = 1.15; S['focus'] = (900, 660)
        if lid in ('l14', 'l16'): S['base']['minh'] = dict(pose='point')
        if lid in ('l16', 'l17', 'l18'): S['zoom'] = 1.4; S['focus'] = (760, 690)
        if lid == 'l19': S['zoom'] = lerp(1.35, 1.7, TL.u_of(lid, t)); S['focus'] = (840, 690); S['shake'] = 8; tint(S, (1, .15, .1, .18)); S['base']['bajie'] = dict(pose='tantrum')
    if sm <= t < smE:
        u2 = (t-sm)/(smE-sm)
        X['bajie'] = lerp(840, 1430, ease(cl(u2/.28))); S['base']['bajie'] = dict(pose=run_pose(t, 12) if u2 < .28 else 'tantrum')
        S['base']['wukong'] = dict(pose='tantrum'); X['minh'] = 480; S['base']['minh'] = dict(pose='stand')
        if u2 < .28: S['items'].append((lambda cr, x, y, s: dark_hands(cr, wx0, 880, 1.2, 1.0, t), 0, 0, 1))
        else:
            fk = cl((u2-.28)/.3); X['impboss'] = lerp(1500, 2250, ease(fk)); D['impboss'] = -260*math.sin(fk*math.pi); S['base']['impboss'] = FALL()
            S['shake'] = 12*max(0, 1-(u2-.28)/.3)
        if u2 >= .45:
            su = cl((u2-.45)/.25); S['items'].append((lambda cr, x, y, s, su=su: staff_big(cr, x, y, s, lerp(-1.2, 0, su**2), 2.1), wx0+180, 880, 1.0)); S['base']['wukong'] = dict(pose='point')
            if su >= 1:
                S['shake'] = 18*max(0, 1-(u2-.7)/.3); S['flash'] = max(0, .7-(u2-.7)*3)
                for key in ('imp1', 'imp2', 'imp3'): kk = cl((u2-.7)/.3); X[key] = lerp(1700, 2300, ease(kk)); D[key] = -200*math.sin(kk*math.pi)
        S['zoom'] = 1.2; S['focus'] = (1100, 660)
    if t >= smE:
        for key in ('imp1', 'imp2', 'imp3'): S['show'].discard(key)
        kd = cl((t-smE)/.6); X['impboss'] = lerp(2100, 1250, ease(kd)); X['bajie'] = 1090; D['impboss'] = 0
        S['base']['impboss'] = dict(pose='kneel', eyes='dots', sweat=1) if kd >= 1 else dict(pose='fall', eyes='dots'); S['base']['bajie'] = dict(pose='point'); S['base']['wukong'] = dict(pose='cross'); X['minh'] = 480; S['base']['minh'] = dict(pose='stand')
        cam(S, TL, t, {'minh': 480, 'wukong': 760, 'bajie': 1090, 'impboss': 1250}, z0=1.4, z1=1.55, wide=(1.2, 1.3))
        if lid is None: S['zoom'] = 1.3; S['focus'] = (1000, 690)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    if t < SC['clash'][1]: S['x']['bajie'] = 250; S['x']['minh'] = 420; S['base']['bajie'] = dict(pose='cheer'); S['base']['minh'] = dict(pose='headhold')   # 2 nguoi dung ngoai rìa cổ vũ/hốt hoảng, nhường sân cho Ngộ Không
    fightfx.hook(S, t, TL, fights.ep03_s6)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
