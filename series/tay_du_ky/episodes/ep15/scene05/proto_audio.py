import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np, playaudio, proto_action as B
OUT = pathlib.Path(r'C:\Users\as\tdk_work\proto_audio')   # tru mix rieng, khong ghi de mix that cua canh
def sfx(a, SC):
    A = B.A; R = A.real
    for l in ('l1', 'l4', 'l7'): a.boom(SC[l][0]+.3, .2)
    for ms in A.moves.values():
        for t0, t1, x0, x1, ez, ps in ms:
            if abs(x1-x0) > 150: a.swoosh(R(t0)+.02, d=max(.25, t1-t0), g=.2)
    for pl in A.paths.values():
        for p in pl:
            k = p['keys']
            if max(abs(k[i+1][1]-k[i][1])+abs(k[i+1][2]-k[i][2]) for i in range(len(k)-1)) > 220: a.swoosh(R(k[0][0]), d=min(.6, k[-1][0]-k[0][0]), g=.22)
    for h in A.hits:
        tt = R(h['t']); a.punch(tt, g=(.45 if h['size'] < .7 else .95), heavy=1.6 if h['size'] > 1.3 else 1.0)
        if h['size'] > 1.0: a.boom(tt, .22)
        if h['crack']: a.add(a.noise(.5, int(h['t']*7))*np.exp(-np.linspace(0, 6, int(.5*48000)))*.25, tt+.02)
        for k in range(h['debris']):
            a.add(a.tone(900+(k*173 % 700), .06, .4, 60), tt+.35+k*.07+(k*37 % 5)*.03, .18)
    for t0, dur, x, y, fn, size, kw in A.fxs:
        if fn.__name__ == 'fx_bolt': a.swoosh(R(t0), d=dur, g=.26); a.tone(220, .3, .3, 5); a.add(a.tone(180, .5, .35, 3), R(t0), .2)
        elif fn.__name__ == 'fx_lightning':
            for k in range(8): a.add(a.noise(.07, k+int(t0*10))*np.exp(-np.linspace(0, 5, int(.07*48000)))*.5, R(t0)+k*.27, .35)
        elif fn.__name__ == 'fx_aura': a.add(a.tone(70, dur, .4, .3)*np.linspace(0, 1, int(dur*48000))**1.5, R(t0), .35)
playaudio.mix(B.NS, OUT, sfx, bpm=128)
