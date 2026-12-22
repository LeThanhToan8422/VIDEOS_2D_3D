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
for lid, (a, b, k) in B.SCHED.items():
    if k != 'line': continue
    v = readwav(f'{B.AUD}/s2_{lid}.wav'); v = v/max(.01, np.abs(v).max())*.9
    who = B.LINFO[lid][0]
    if who == 'sys':   # robotic: ring-mod a little + slight bitcrush feel
        n = np.arange(len(v))/SR; v = (v*(.75+.25*np.sin(2*np.pi*55*n))).astype(np.float32); v = np.tanh(v*1.3)
    if lid == 'l9': v = np.tanh(v*1.8)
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
S = B.SCHED
bell(.3, .45); [chirp(.5+k*.4+rnd.random()*.2) for k in range(6)]; [chirp(5+rnd.random()*3+k*2.5) for k in range(5)]
bell(S['wind'][0]-.2, .3)
a, b, _ = S['wind']; add(noise(b-a, 2)*np.sin(np.linspace(0, np.pi, int((b-a)*SR)))*.1, a)
for tt in (S['wind'][0], S['wind'][1], S['l9'][0], S['boot'][0]): whoosh(tt)
for k in range(3): beep(S['boot'][0]+.1+k*.18, 1400+k*300)
beep(S['l12'][0]-.05, 1800, .2)
for l in ('l16', 'l18', 'l20'): buzz(S[l][0]-.03)
add(tone(1600, 1.2, .3, 3), S['l26'][0]+1.0); add(tone(2400, 1.0, .2, 4), S['l26'][0]+1.0)     # ting
a = S['throw'][0]; whoosh(a, .5, .1); add(tone(90, .3, .6, 14), S['throw'][1]-.15)
add(tone(700, .15, .3, 10), S['l29'][0]-.02)
# l9 impact
add(tone(70, .5, .7, 8), S['l9'][0]); add(tone(60, .6, .8, 6), S['l3'][0]-.0)
# music: pentatonic pluck pattern (A minor pent), 84bpm, quiet
sc = [220, 261.6, 293.7, 329.6, 392, 440]; beat = 60/84; k = 0; t = 1.0
rr = random.Random(11)
while t < END-1:
    f = sc[(k*3+rr.randrange(3)) % len(sc)]*(1 if rr.random() < .7 else 2); add(tone(f, 1.0, .5, 3.5), t, .07)
    if k % 4 == 0: add(tone(sc[0]/2, 1.6, .5, 2), t, .06)
    t += beat*(1 if rr.random() < .6 else .5); k += 1
pad = (np.sin(2*np.pi*110*T)+.6*np.sin(2*np.pi*164.8*T))*.012*np.clip(T/3, 0, 1)*np.clip((END-T)/2, 0, 1); mix += pad.astype(np.float32)
mix = np.tanh(mix*1.05); mix = mix/np.max(np.abs(mix))*.9
out = (mix*32767).astype(np.int16); w = wave.open(str(B.HERE/'audio'/'mix.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close(); print('ok', END)
