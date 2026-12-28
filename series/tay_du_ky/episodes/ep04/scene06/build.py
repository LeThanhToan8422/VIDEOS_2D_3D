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

cfg = dict(dir=HERE, ep='ep04', sc='scene06', bg='riverbank', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=300, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=560, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=790, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=1010, R=125, kw=dict(staff=True)), wboss=dict(fn=naga, x=1650, R=135, dy=-75, kw=dict(boss=True, spear=False)), wimp=dict(fn=naga, x=1400, R=112, kw=dict(spear=False), dy=-62), wimp2=dict(fn=naga, x=1500, R=112, kw=dict(spear=False), dy=-62), wimp3=dict(fn=naga, x=1880, R=112, kw=dict(spear=False), dy=-62), sys=dict(fn=system_orb, x=700, R=125, orb=True)),
  beats_after={'l21': [('smash', 6.0)]}, head=[('horn', 2.2)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l13', 'l17', 'l19'])
    sm = SC['smash'][0]; smE = SC['smash'][1]; hn = SC['horn']
    for k in ('wimp', 'wimp2', 'wimp3', 'wboss'): X.setdefault(k, 1700)
    X.update(wimp=1400, wimp2=1500, wimp3=1880, wboss=1650, satang=1010, minh=300, wukong=560, bajie=790)
    for k in ('wimp', 'wimp2', 'wimp3'): S['base'][k] = dict(pose='stand')
    water_on = True
    # opening: horn blows, raft slides in
    if t < hn[1]:
        u0 = t/(hn[1]-hn[0]); X['wboss'] = lerp(2300, 1650, ease(cl(u0/.6)))
        for k, x1 in (('wimp', 1400), ('wimp2', 1500), ('wimp3', 1880)): X[k] = lerp(x1+700, x1, ease(cl(u0/.6)))
        if u0 > .6: S['items'].append((lambda cr, x, y, s, t=t: conch(cr, 1600, 700, 1.0, -.6, .6+.4*math.sin(t*12)), 0, 0, 1)); S['shake'] = 4
        S['zoom'] = 1.15; S['focus'] = (1250, 650)
    S['items'].append((lambda cr, x, y, s, xb=X['wboss']: raft(cr, xb, 838, 1.25), 0, 0, 1))
    if t < SC['l14'][0]+2.0 or t >= sm:
        S['items'].append((lambda cr, x, y, s, t=t: wave_strip(cr, 1300, 1930, 806, t, 50, .92), 0, 0, 1))
    # l5-l7: water wall vs Wukong's staff
    l5, l7 = SC['l5'], SC['l7']
    if l5[0] <= t < SC['l8'][0]:
        k = cl((t-l5[0]-.5)/1.8); wx_ = lerp(1500, 700, ease(k))
        S['items'].append((lambda cr, x, y, s, wx_=wx_, t=t: waterwall(cr, wx_, 880, 1.3, t), 0, 0, 1))
        if t >= l7[0]: S['items'].append((lambda cr, x, y, s: staff_big(cr, x, y, s, 0, 1.1), 690, 890, 1.0)); S['base']['wukong'] = dict(pose='point'); S['shake'] = 8
    if t >= l7[0] and t < sm: S['base']['wukong'] = dict(pose='point') if t < SC['l8'][0]+.5 else dict(pose='stand')
    # l8-l10: Bat Gioi fights two imps ashore
    if SC['l8'][0] <= t < SC['l11'][0]:
        k = cl((t-SC['l8'][0])/2.0); X['bajie'] = lerp(790, 1150, ease(k)); S['base']['bajie'] = dict(pose=run_pose(t, 10)) if k < 1 else dict(pose='tantrum')
        for i, kk in enumerate(('wimp', 'wimp2')):
            X[kk] = lerp(1500+i*120, 1230+i*60, ease(k)); D[kk] = -60
            if k >= 1: X[kk] = 1230+i*60+(160 if t > SC['l10'][0] else 0)*0; S['base'][kk] = FALL() if (i == 0 or t > SC['l10'][0]) else dict(pose='stand'); D[kk] = -140*math.sin(cl((t-SC['l8'][0]-2.0)/.5)*math.pi) if i == 0 else 0
    # l11-l13: Sa Tang plants the staff, rune barrier
    if t >= SC['l11'][0] and t < sm:
        kd = cl((t-SC['l11'][0])/.7); X['bajie'] = 880 if t >= SC['l11'][0] else X['bajie']; X['wukong'] = 600; X['minh'] = 380
        S['base']['satang'] = dict(pose='point'); S['base']['bajie'] = dict(pose='stand') if t < SC['l15'][0] else S['base'].get('bajie')
        kd2 = kd if t < SC['l14'][0]+1.4 else max(0, 1-(t-SC['l14'][0]-1.4)/.6)
        S['items'].append((lambda cr, x, y, s, kd=kd2, t=t: shield_ring(cr, 700, 890, kd, t, 460), 0, 0, 1))
        for kk, x0 in (('wimp', 1500), ('wimp2', 1620), ('wimp3', 1860)):
            if SC['l11'][0]+.8 <= t < SC['l14'][0]: X[kk] = lerp(x0, 1100+(x0-1500)*.2, ease(cl((t-SC['l11'][0]-.8)/1.0))); D[kk] = -20*math.sin(t*10); S['base'][kk] = dict(pose=run_pose(t, 10)) if t < SC['l11'][0]+1.8 else FALL()
            if kk == 'wimp3': pass
    # l14: giant water spear vs Sa Tang
    if SC['l14'][0] <= t < SC['l15'][0]+.2:
        k = cl((t-SC['l14'][0]-.4)/.6); S['items'].append((lambda cr, x, y, s, k=k, t=t: water_spear(cr, 1620, 760, 1080, 800, t, k), 0, 0, 1)); S['shake'] = 10*k; S['flash'] = .2*k
    if t >= SC['l15'][0] and t < sm: # Bat Gioi thrown into the bushes, Wukong bound
        k = cl((t-SC['l15'][0])/.7); X['bajie'] = lerp(880, 140, ease(k)); D['bajie'] = -200*math.sin(k*math.pi); S['base']['bajie'] = dict(pose='fall') if k < 1 else dict(pose='fall', eyes='dots', mouth='vO')
    if t >= SC['l16'][0] and t < sm:
        S['items'].append((lambda cr, x, y, s, t=t: water_ring(cr, 600, 885, 1.2, t), 0, 0, 1)); S['base']['wukong'] = dict(pose='tantrum')
    if t >= SC['l17'][0] and t < sm: S['items'].append((lambda cr, x, y, s, t=t: conch(cr, 1600, 700, 1.0, -.6, .8+.2*math.sin(t*10)), 0, 0, 1))
    if lid == 'l17': panel(S, 300, 40, 1320, 330, 'THIẾT BỊ ĐIỀU KHIỂN THỦY LƯU', ['Nguồn năng lượng: TÙ VÀ'], R=38); S['zoom'] = 1.1; S['focus'] = (960, 640)
    if lid == 'l19': panel(S, 300, 40, 1320, 330, 'ĐỘ CHÍNH XÁC PHÂN TÍCH', ['72%'], R=44, warn=True); S['zoom'] = 1.1; S['focus'] = (960, 640)
    # ---- smash beat
    if sm <= t < smE:
        u2 = (t-sm)/(smE-sm); X['wukong'] = 600; S['base']['wukong'] = dict(pose='stand')
        if u2 < .2: S['flash'] = .6*(1-u2/.2); S['show'].discard('wukong')
        elif u2 < .5: S['show'].discard('wukong')
        if .25 <= u2 < .8:
            kc = cl((u2-.25)/.3); S['items'].append((lambda cr, x, y, s, kc=kc: conch(cr, lerp(1600, 1300, kc), lerp(705, 220, math.sin(kc*math.pi)) if kc < 1 else 705, 1.0, kc*14, .8), 0, 0, 1)) if u2 < .5 else None
        if .22 <= u2 < .5: S['show'].add('wukong'); X['wukong'] = 1900; S['base']['wukong'] = dict(pose='tantrum'); D['wukong'] = -70
        if u2 >= .5: S['show'].add('wukong'); X['wukong'] = lerp(1900, 640, ease(cl((u2-.5)/.2)))
        ks = cl((u2-.15)/.5); S['items'].append((lambda cr, x, y, s, ks=ks: ell(cr, lerp(300, 790, ks), lerp(760, 880, ks)-math.sin(ks*math.pi)*130, 22, 14) and None or (cr.set_source_rgb(.55, .5, .45), cr.fill()), 0, 0, 1)) if u2 < .65 else None
        if u2 > .55: kk = cl((u2-.55)/.2); S['items'].append((lambda cr, x, y, s, kk=kk: staff_big(cr, x, y, s, 1.45-kk*.2, .8), 1100, 800, 1.0)) if False else None
        if .5 <= u2 < .62: S['flash'] = .7*(1-(u2-.5)/.12); S['shake'] = 14
        if u2 >= .62:
            for k in ('wimp', 'wimp2', 'wimp3', 'wboss'): S['base'][k] = FALL() if u2 < .8 else dict(pose=run_pose(t, 10)); D[k] = -60
            for k in ('wimp', 'wimp2', 'wimp3'): X[k] = lerp(X[k], 2400, ease(cl((u2-.75)/.25)))
            S['items'].append((lambda cr, x, y, s, t=t: wave_strip(cr, 1200, 1930, 760, t, 90, .5), 0, 0, 1))
        S['zoom'] = 1.1; S['focus'] = (1000, 650)
    if t >= smE:
        for k in ('wimp', 'wimp2', 'wimp3'): S['show'].discard(k)
        X['wboss'] = 1700; S['base']['wboss'] = dict(pose='kneel', eyes='dots'); X['wukong'] = 640; S['base']['wukong'] = dict(pose='cross'); X['satang'] = 1010; X['bajie'] = 300; X['minh'] = 380
        S['base']['bajie'] = dict(pose='headhold') if lid in ('l22', 'l23', None) else dict(pose='stand')
        S['base']['minh'] = dict(pose='shrug') if lid == 'l23' else dict(pose='stand')
        cam(S, TL, t, {'minh': 380, 'wukong': 640, 'bajie': 300, 'satang': 1010}, z0=1.35, z1=1.5, wide=(1.1, 1.2))
        if lid is None: S['zoom'] = 1.1; S['focus'] = (900, 650)
    # default camera for the dialogue stretches
    if hn[1] <= t < sm:
        S['zoom'] = 1.1; S['focus'] = (1060, 650)
        if lid and lid not in ('l17', 'l19', 'l13'):
            sp = TL.LINFO[lid][0]
            if sp in ('wboss', 'wimp'): S['zoom'] = lerp(1.25, 1.4, TL.u_of(lid, t)); S['focus'] = (1600, 690)
            elif sp in X and lid not in ('l5', 'l7', 'l14'): S['zoom'] = lerp(1.3, 1.45, TL.u_of(lid, t)); S['focus'] = (min(max(X[sp], 680), 1250), 690)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    fightfx.hook(S, t, TL, fights.ep04_s6)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
