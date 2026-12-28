"""Audio mix for play.py scenes: voices at their timeline slots + SFX/music helpers. Usage: playaudio.mix(ns, dir, sfx=fn(A), bpm=88)."""
import numpy as np, wave, random, pathlib
SR = 48000


class A:   # helper bundle handed to a scene's sfx() hook
    def __init__(self, END):
        self.END = END; self.mix = np.zeros(int(END*SR), np.float32); self.rnd = random.Random(3)
    def add(self, sig, t, g=1.0):
        i = int(t*SR)
        if i < 0 or i >= len(self.mix): return
        j = min(len(self.mix), i+len(sig)); self.mix[i:j] += sig[:j-i]*g
    def tone(self, f, d, g=.3, dec=6):
        x = np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*x)*np.exp(-x*dec)*g).astype(np.float32)
    def noise(self, d, seed=0): return np.random.default_rng(seed).normal(0, 1, int(d*SR)).astype(np.float32)
    def beep(self, t, f=1200, d=.15, g=.3): self.add(self.tone(f, d, g, 14), t)
    def buzz(self, t, g=.25):
        x = np.arange(int(.45*SR))/SR; self.add((np.sign(np.sin(2*np.pi*110*x))*np.exp(-x*3)*g*.5).astype(np.float32), t)
    def whoosh(self, t, d=.5, g=.12): self.add(self.noise(d, int(t*10))*np.sin(np.linspace(0, np.pi, int(d*SR)))**2*g, t)
    def punch(self, t, g=.9, heavy=1.0):
        """tieng dam/va cham: thump tram + nhieu ngan + cu 'bop' sac"""
        x = np.arange(int(.5*SR))/SR
        thump = np.sin(2*np.pi*(150*np.exp(-x*22)+48)*x)*np.exp(-x*(11/heavy))
        crack = self.noise(.5, int(t*100)+1)*np.exp(-x*38)*.7
        self.add(((thump+crack)*.9).astype(np.float32), t, g)
    def swoosh(self, t, d=.32, g=.16):
        n = int(d*SR); x = np.linspace(0, 1, n); sig = np.convolve(self.noise(d, int(t*13)+7), np.ones(6)/6, 'same')*np.sin(np.pi*x)**1.5
        self.add(sig.astype(np.float32), t, g)
    def boom(self, t, g=.8):
        x = np.arange(int(2.0*SR))/SR; self.add((np.sin(2*np.pi*(60*np.exp(-x*1.2)+25)*x)*np.exp(-x*1.8)+self.noise(2.0, 9)*np.exp(-x*6)*.5).astype(np.float32), t, g)
    def ping(self, t, g=.3):
        for k, f in enumerate((660, 880, 1320)): self.beep(t+k*.12, f, .2, g)
    def bell(self, t, g=.4):
        for f, a in ((220, 1), (312, .6), (445, .5), (621, .3), (880, .2)): self.add(self.tone(f, 3.0, a*g, 1.5), t)
    def music(self, bpm=88, seed=5, g=.06, scale=(220, 261.6, 293.7, 329.6, 392, 440)):
        beat = 60/bpm; k = 0; t = 1.0; rr = random.Random(seed)
        while t < self.END-1:
            f = scale[(k*3+rr.randrange(3)) % len(scale)]*(1 if rr.random() < .7 else 2); self.add(self.tone(f, 1.0, .5, 3.5), t, g)
            if k % 4 == 0: self.add(self.tone(scale[0]/2, 1.6, .5, 2), t, g*.85)
            t += beat*(1 if rr.random() < .6 else .5); k += 1


AMB = dict(  # bg -> mood am thanh nen
    ngu_hanh_son='dusk', mountain_road='day', foothill='day', village='day', forest='day', forest_deep='day', riverbank='day', lake='day', lang_tieu='day', tich_loi='day', courtyard='day',
    cave='cave', ancient_cave='cave', bone_cave='cave', mine_pit='cave', heifeng='cave',
    shop='room', tea_house='room', inn_room='room', ox_hall='room', market='room', hoa_van='room', alley='room', heaven_room='room')


def _lp(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:]-c[:-k])/k; return np.concatenate([np.zeros(k-1, x.dtype), y]).astype(np.float32)


def ambience(END, moods_at):
    """lop am thanh moi truong theo bg tung luc: gio, chim, dế, giot nuoc trong hang, tieng phong. moods_at: list mood moi 0.5s"""
    n = int(END*SR); rng = np.random.default_rng(11); tt = np.arange(n)/SR; out = np.zeros(n, np.float32)
    def gain(m):
        g = np.array([1.0 if mm == m else 0.0 for mm in moods_at], np.float32)
        if g.sum() == 0: return None
        return np.interp(tt, np.arange(len(g))*.5, _lp(np.pad(g, (4, 4), mode='edge'), 5)[4:4+len(g)]).astype(np.float32)
    wind = _lp(rng.normal(0, 1, n).astype(np.float32), 90); wind = wind/np.abs(wind).max()*(.55+.45*np.sin(tt*.5+1)*np.sin(tt*.23))
    for m in set(moods_at):
        g = gain(m)
        if g is None: continue
        sig = np.zeros(n, np.float32)
        if m in ('day', 'dusk'):
            sig += wind*.05
            if m == 'day':
                t = 1.5
                while t < END-1:      # chim hot: chuoi 2-4 tieng tit
                    for k in range(int(rng.integers(2, 5))):
                        d = .09; x = np.arange(int(d*SR))/SR; f = rng.uniform(2600, 3800)
                        ch = np.sin(2*np.pi*(f+900*x/d*rng.choice([-1, 1]))*x)*np.sin(np.pi*x/d)*.05
                        i = int((t+k*.13)*SR); j = min(n, i+len(ch)); sig[i:j] += ch[:j-i]
                    t += rng.uniform(3.5, 8)
            else:                      # ve sau hoang hon: de keu
                cr = np.sin(2*np.pi*4300*tt)*(np.sin(2*np.pi*(26+2*np.sin(tt*.3))*tt) > .3)*.012; sig += cr.astype(np.float32)*(.7+.3*np.sin(tt*.4))
        elif m == 'cave':
            rum = _lp(rng.normal(0, 1, n).astype(np.float32), 400); sig += rum/np.abs(rum).max()*.07
            t = 2.0
            while t < END-1:           # giot nuoc nho + vang
                x = np.arange(int(.6*SR))/SR; dr = np.sin(2*np.pi*(1500+700*np.exp(-x*30))*x)*np.exp(-x*22)*.09; dr = dr+np.concatenate([np.zeros(int(.17*SR)), dr[:-int(.17*SR)]])*.35
                i = int(t*SR); j = min(n, i+len(dr)); sig[i:j] += dr[:j-i]; t += rng.uniform(2.5, 6)
        else:                          # tieng phong
            sig += _lp(rng.normal(0, 1, n).astype(np.float32), 150)*.9*0+_lp(rng.normal(0, 1, n).astype(np.float32), 300)*.35
        out += sig*g
    return out


def auto_sfx(a, ns):
    """SFX tu dong theo cam xuc tung cau: dau cau shock/panic (giat), rage (bop), joy (chuong), confused (xit len) + swoosh khi chuyen nguoi noi + buoc chan khi nguoi noi buoc toi"""
    TL = ns['TL']; S = ns['S_']; KIND = ns.get('KIND', {}); prev = None
    for lid, (t0, t1, k) in S.items():
        if k != 'line': continue
        who = TL.LINFO[lid][0]; ks = KIND.get(lid, ('neutral', 'neutral'))[0]
        if prev is not None and who != prev and who != 'sys': a.swoosh(t0-.04, .22, .06)
        if ks in ('shock', 'panic'):
            a.swoosh(t0, .25, .12); x = np.arange(int(.35*SR))/SR; a.add((np.sin(2*np.pi*(1100-1300*x)*x)*np.exp(-x*7)*.18).astype(np.float32), t0+.05)
        elif ks == 'rage': a.punch(t0+.04, .32, .5)
        elif ks == 'joy': a.beep(t0+.02, 1320, .12, .1); a.beep(t0+.12, 1760, .14, .1)
        elif ks == 'confused':
            x = np.arange(int(.3*SR))/SR; a.add((np.sin(2*np.pi*(420+520*x/.3)*x)*np.sin(np.pi*x/.3)*.12).astype(np.float32), t0+.03)
        if ks in ('rage', 'panic', 'scheme', 'smug', 'joy', 'plead'):
            for j, dt in enumerate((.08, .26)): a.add((np.sin(2*np.pi*(90-20*np.arange(int(.09*SR))/SR*6)*np.arange(int(.09*SR))/SR)*np.exp(-np.arange(int(.09*SR))/SR*50)*.35).astype(np.float32), t0+dt, 1.0)
        prev = who


def readwav(p):
    w = wave.open(p); n = w.getnframes(); sr = w.getframerate(); d = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)/32768
    t = np.arange(int(len(d)*SR/sr))/SR*sr; return np.interp(t, np.arange(len(d)), d).astype(np.float32)


def mix(ns, d, sfx=None, bpm=88, prefix='', seed=5):
    d = pathlib.Path(d); TL = ns['TL']; S = ns['S_']; END = ns['END_T']+.2; a = A(END)
    for lid, (t0, t1, k) in S.items():
        if k != 'line': continue
        v = readwav(str(d/'audio'/f'{prefix}{lid}.wav')); v = v/max(.01, np.abs(v).max())*.9; who = TL.LINFO[lid][0]
        if who == 'sys':
            n = np.arange(len(v))/SR; v = np.tanh((v*(.75+.25*np.sin(2*np.pi*55*n)))*1.3).astype(np.float32)
        elif who == 'mys':
            e = np.zeros_like(v); dl = int(.18*SR); e[dl:] = v[:-dl]*.45; v = (v*.8+e)
            v = np.convolve(v, np.ones(4)/4, 'same').astype(np.float32)
        elif lid and TL.LINFO[lid][1].isupper() is False and TL.LINFO[lid][1].upper() == TL.LINFO[lid][1]: v = np.tanh(v*1.5)
        a.add(v, t0, 1.0)
    voice = np.abs(a.mix).copy()
    if sfx: sfx(a, S)
    if ns.get('bg_at'): auto_sfx(a, ns)
    bed = A(END); bed.music(bpm, seed)
    if ns.get('bg_at'):
        try: bed.mix += ambience(END, [AMB.get(ns['bg_at'](x*.5), 'room') for x in range(int(END*2)+1)])[:len(bed.mix)]
        except Exception as e: print('ambience skip', e)
    env = _lp(voice, int(.25*SR)); env = np.clip(env/ (np.percentile(env, 95)+1e-6), 0, 1)     # nhac + am nen nhuong cho giong noi (ducking)
    a.mix += bed.mix*(1-.55*env)
    t = np.arange(len(a.mix))/SR; a.mix += ((np.sin(2*np.pi*110*t)+.6*np.sin(2*np.pi*164.8*t))*.012*np.clip(t/3, 0, 1)*np.clip((END-t)/2, 0, 1)).astype(np.float32)
    m = np.tanh(a.mix*1.05); m = m/np.max(np.abs(m))*.9
    out = (m*32767).astype(np.int16); w = wave.open(str(d/'audio'/'mix.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close(); print('ok', END)
