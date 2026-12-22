import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
AUD = str(HERE/'audio')
import numpy as np, wave, random
from tmap import to_new
SR = 48000; END = 45.8
mix = np.zeros(int(END*SR), np.float32)
def add(sig, t, g=1.0):
    i = int(t*SR); j = min(len(mix), i+len(sig)); 
    if i < len(mix): mix[i:j] += sig[:j-i]*g
def readwav(p):
    w = wave.open(p); n = w.getnframes(); sr = w.getframerate(); d = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)/32768
    t = np.arange(int(len(d)*SR/sr))/SR*sr; return np.interp(t, np.arange(len(d)), d).astype(np.float32)
START = {'m1': 1.8, 'm4': 9.0, 'm5': 26.4, 'm6': 29.6, 'm7': 37.0, 'm8': 42.2}
F = {'m1': AUD+'/s1_m1.wav', 'm4': AUD+'/s1_m4s.wav', 'm5': AUD+'/s1_m5.wav', 'm6': AUD+'/s1_m6.wav', 'm7': AUD+'/s1_m7.wav', 'm8': AUD+'/s1_m8.wav'}
for k, p in F.items():
    v = readwav(p); v = v/max(.01, np.abs(v).max())*.9
    if k == 'm8': v = np.tanh(v*1.6)
    add(v, START[k], 1.0)
rnd = random.Random(2)
def click(f=2200, d=.035):
    n = int(d*SR); t = np.arange(n)/SR; return (np.random.default_rng(rnd.randrange(999)).normal(0, 1, n)*np.exp(-t*140)*.6+np.sin(2*np.pi*f*t)*np.exp(-t*160)*.3).astype(np.float32)
def typing(t0, t1, rate=9, g=.22):
    t = t0
    while t < t1: add(click(rnd.choice([1800, 2200, 2600])), t, g*rnd.uniform(.5, 1)); t += rnd.expovariate(rate)
typing(.1, 1.8, 11, .3); typing(1.8, 7.2, 6, .12); typing(to_new(26), to_new(31.5), 14, .3)
def beep(t, f=1000, d=.18, g=.3):
    n = int(d*SR); x = np.arange(n)/SR; add((np.sin(2*np.pi*f*x)*np.minimum(1, (n-np.arange(n))/(.02*SR))*np.minimum(1, np.arange(n)/(.005*SR))).astype(np.float32), t, g)
for k in range(8): beep(to_new(20.0)+k*.3, 1000+ (k % 2)*300)
def tone_sweep(t0, d, f0, f1, g):
    n = int(d*SR); f = np.linspace(f0, f1, n); ph = np.cumsum(2*np.pi*f/SR); env = np.sin(np.linspace(0, np.pi, n))**1.5
    add((np.sin(ph)*env).astype(np.float32), t0, g)
RT = to_new(32.0); RD = to_new(37.2)-RT
tone_sweep(RT, RD, 120, 2400, .22)       # suction riser
tone_sweep(RT, RD, 130, 900, .15)
ns = np.random.default_rng(5).normal(0, 1, int(RD*SR)).astype(np.float32); env = np.linspace(0, 1, len(ns))**2; add(ns*env*.12, RT)
# whoosh at cut points
for tw in (to_new(8.0), to_new(20.0), to_new(22.4)):
    n = int(.5*SR); w = np.random.default_rng(int(tw)).normal(0, 1, n).astype(np.float32)*np.sin(np.linspace(0, np.pi, n))**2; add(w*.1, tw-.25)
# boom
n = int(2.2*SR); x = np.arange(n)/SR; boom = np.sin(2*np.pi*(60*np.exp(-x*1.2)+25)*x)*np.exp(-x*1.6)+np.random.default_rng(9).normal(0, 1, n)*np.exp(-x*5)*.5
add(boom.astype(np.float32), to_new(37.2), .85)
# music bed: dark pulsing pad, ducked quietly under dialogue
t = np.arange(len(mix))/SR
pad = sum(np.sin(2*np.pi*f*t)*a for f, a in ((55, .5), (82.4, .3), (110, .25), (130.8, .15)))*(.6+.4*np.sin(2*np.pi*t/4))
pulse = np.sin(2*np.pi*110*t)*np.clip(np.sin(2*np.pi*2*t), 0, 1)**4*.3
bed = ((pad+pulse)*.05).astype(np.float32); bed *= np.clip((t-1.0)/1.5, 0, 1)*np.clip((to_new(37.3)-t)/.4, 0, 1)
mix += bed
mix = np.tanh(mix*1.1)/np.max(np.abs(np.tanh(mix*1.1)))*.9
mix[-int(.05*SR):] *= np.linspace(1, 0, int(.05*SR))
out = (mix*32767).astype(np.int16); w = wave.open(AUD+'/mix.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close(); print('audio ok')
