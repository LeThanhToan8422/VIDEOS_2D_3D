import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, wave, random
import build as B
SR = 48000; END = B.END_T+.2
mix = np.zeros(int(END*SR), np.float32); rnd = random.Random(3); T = np.arange(len(mix))/SR
def add(sig, t, g=1.0):
    i = int(t*SR)
    if i < 0 or i >= len(mix): return
    j = min(len(mix), i+len(sig)); mix[i:j] += sig[:j-i]*g
def readwav(p):
    w = wave.open(p); n = w.getnframes(); sr = w.getframerate(); d = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)/32768
    t = np.arange(int(len(d)*SR/sr))/SR*sr; return np.interp(t, np.arange(len(d)), d).astype(np.float32)
for lid, (a, b, k) in B.S_.items():
    if k != 'line': continue
    v = readwav(f'{B.AUD}/{lid}.wav'); v = v/max(.01, np.abs(v).max())*.9
    who = B.TL.LINFO[lid][0]
    if who == 'sys':   # robotic: ring-mod a little + slight bitcrush feel
        n = np.arange(len(v))/SR; v = (v*(.75+.25*np.sin(2*np.pi*55*n))).astype(np.float32); v = np.tanh(v*1.3)
    add(v, a, 1.0)
def tone(f, d, g=.3, dec=6):
    n = int(d*SR); x = np.arange(n)/SR; return (np.sin(2*np.pi*f*x)*np.exp(-x*dec)*g).astype(np.float32)
def bell(t, g=.4):
    for f, a in ((220, 1), (312, .6), (445, .5), (621, .3), (880, .2)): add(tone(f, 3.5, a*g, 1.4), t)
def chirp(t):
    n = int(.12*SR); x = np.arange(n)/SR; f = 3000+1500*np.sin(2*np.pi*14*x); add((np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x/.12)*.12).astype(np.float32), t)
def noise(d, seed): return np.random.default_rng(seed).normal(0, 1, int(d*SR)).astype(np.float32)
def beep(t, f=1200, d=.15, g=.3): add(tone(f, d, g, 14)*(1+0), t)
def buzz(t, g=.35):
    n = int(.45*SR); x = np.arange(n)/SR; add((np.sign(np.sin(2*np.pi*110*x))*np.exp(-x*3)*g*.5).astype(np.float32), t)
def whoosh(t, d=.5, g=.12):
    n = int(d*SR); add(noise(d, int(t*10))*np.sin(np.linspace(0, np.pi, n))**2*g, t)
S = B.S_
bell(.2, .35); [chirp(.4+k*.5+rnd.random()*.2) for k in range(4)]
# spit: water burst + whoosh
a = S['spit'][0]; add(noise(.5, 5)*np.sin(np.linspace(0, np.pi, int(.5*SR)))**2*.25, a+.1); whoosh(a, .4, .1)
# quest panel
a = S['quest'][0]
for k, f in enumerate((660, 880, 1320)): beep(a+k*.12, f, .2, .3)
whoosh(a, .5, .12); add(tone(1760, 1.0, .25, 3), a+.4)
for l in ('l16', 'l18', 'l20', 'l22', 'l24', 'l25', 'l27', 'l29', 'l31', 'l33'):
    if l in S: buzz(S[l][0]-.03, .25)
# thunder
a = S['thunder'][0]; add(noise(1.6, 9)*np.exp(-np.arange(int(1.6*SR))/SR*2.2)*.6, a+.3); add(tone(55, 1.2, .8, 2.5), a+.3); add(noise(.15, 4)*.5, a+.28)
sc = [220, 261.6, 293.7, 329.6, 392, 440]; beat = 60/92; k = 0; t = 1.0
rr = random.Random(5)
while t < END-1:
    f = sc[(k*3+rr.randrange(3)) % len(sc)]*(1 if rr.random() < .7 else 2); add(tone(f, 1.0, .5, 3.5), t, .06)
    if k % 4 == 0: add(tone(sc[0]/2, 1.6, .5, 2), t, .05)
    t += beat*(1 if rr.random() < .6 else .5); k += 1
mix = np.tanh(mix*1.05); mix = mix/np.max(np.abs(mix))*.9
out = (mix*32767).astype(np.int16); w = wave.open(str(B.HERE/'audio'/'mix.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close(); print('ok', END)
