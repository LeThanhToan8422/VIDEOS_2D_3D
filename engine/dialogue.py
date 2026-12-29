"""Dialogue timeline for dialogue-driven scenes: schedule lines + beats, word timings, lip-sync tracks, subtitles.
Usage: tl = Timeline(LINES, DUR, AUD, beats_after={'l7': [('wind', 3.4)]}, head=[('open', 3.2)], tail=[('end', 1.6)])"""
import wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
import anim
W, HH = 1920, 1080
FONT = ImageFont.truetype('C:/Windows/Fonts/verdanab.ttf', 54)
SUBCOL = {'trankha': (170, 225, 190), 'nhilang': (150, 190, 255), 'haotk': (200, 200, 215), 'nguu': (235, 170, 120), 'honghai': (255, 120, 90), 'ngochoang': (255, 220, 90), 'quanam': (255, 235, 245), 'thienvuong': (255, 190, 120), 'cuuvi': (230, 150, 255), 'minh': (255, 214, 60), 'monk': (255, 160, 200), 'sys': (90, 235, 255), 'wukong': (255, 140, 70), 'mys': (200, 160, 255), 'bajie': (255, 170, 185), 'villager': (200, 240, 170), 'granny': (255, 200, 140), 'impboss': (230, 120, 120), 'impscout': (210, 140, 230), 'hacphong': (170, 130, 220), 'satang': (120, 200, 255), 'wboss': (110, 220, 200), 'wimp': (130, 235, 220), 'bachlong': (240, 245, 255), 'longve': (120, 170, 255), 'tbkt': (235, 225, 255), 'tquan': (170, 190, 255), 'hacnha': (200, 190, 245), 'bachcot': (255, 205, 235), 'impb': (190, 170, 240), 'fakem': (170, 255, 210), 'r001': (150, 230, 255)}
def lerp(a, b, u): return a+(b-a)*max(0, min(1, u))
def ease(u): u = max(0, min(1, u)); return u*u*(3-2*u)
def clampf(z, f):
    if z < .96: return (f[0], min(f[1], HH-HH/2/z))   # lui xa that su (zoom<.96): cho phep nhin vuot mep nen (nen duoc keo dan/lap vien)
    z = max(z, 1.0)         # zoom 0.96-1.0 (rung nhe/hoi tho) van khoa trong khung nen
    return (min(max(f[0], W/2/z), W-W/2/z), min(max(f[1], HH/2/z), HH-HH/2/z))
def walk(t, rate=5): return 'walk_a' if int(t*rate) % 2 == 0 else 'walk_b'
def readwav(p):
    w = wave.open(p); n = w.getnframes(); sr = w.getframerate(); d = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)/32768; return d, sr

def schedule(lines, dur, beats_after=None, head=(), tail=()):
    """(SCHED {id: (t0, t1, 'line'|'beat')}, do dai canh) - khong can file wav"""
    seq = [('beat', n, d) for n, d in head]
    for lid, who, sub, say, p in lines:
        pe = min(p, .12) if p < .5 else min(p*.6, .45)   # tight comic timing: short pauses, intentional beats kept
        seq.append(('line', lid, dur[lid]+pe))
        for n, d in (beats_after or {}).get(lid, []): seq.append(('beat', n, d))
    seq += [('beat', n, d) for n, d in tail]
    out = {}; t = 0.0
    for k, i, d in seq: out[i] = (t, t+d, k); t += d
    return out, t


class Timeline:
    def __init__(self, lines, dur, aud, beats_after=None, head=(), tail=(), fps=24, blink_seed=7, prefix=''):
        self.fps = fps; self.SCHED, t = schedule(lines, dur, beats_after, head, tail)
        self.END_T = t; self.LINFO = {l[0]: (l[1], l[2], l[3]) for l in lines}; self.SPAN = {}; self.WORDS = {}; self.TRACK = {}
        for lid in self.LINFO:
            d, sr = readwav(f'{aud}/{prefix}{lid}.wav'); nz = np.where(np.abs(d) > .02)[0]; a, b = nz[0]/sr, nz[-1]/sr; t0 = self.SCHED[lid][0]
            self.SPAN[lid] = (t0+a, t0+b); wts = []
            for w in self.LINFO[lid][1].split():
                base = max(1, len(w.strip('.,!?:…'))) + 1; extra = 3 if w[-1] in '.!?' and not w.endswith('...') else 1.5 if w[-1] in ',:' or w.endswith('...') else 0; wts.append((w, base, extra))
            tot = sum(x[1]+x[2] for x in wts); tt = t0+a; out = []
            for w, bw, ex in wts:
                dd = (b-a)*bw/tot; out.append((w, tt, tt+dd)); tt += dd+(b-a)*ex/tot
            self.WORDS[lid] = out
            self.TRACK[lid] = anim.build_track([(w.strip('.,!?:…'), a_, b_) for w, a_, b_ in out])
        self.BLINK = anim.blink_times(self.END_T, blink_seed)
        import acting
        self.ENV = {lid: acting.envelope(f'{aud}/{prefix}{lid}.wav', fps) for lid in self.LINFO}
    def env_at(self, t, lid):
        if lid is None: return 0.0
        i = int((t-self.SCHED[lid][0])*self.fps); e = self.ENV[lid]; a = self.SPAN[lid][0]-self.SCHED[lid][0]
        i = int((t-self.SCHED[lid][0])*self.fps); return float(e[i]) if 0 <= i < len(e) else 0.0
    def word_idx(self, t, lid):
        if lid is None: return 0
        return sum(1 for w in self.WORDS[lid] if t >= w[1])
    def cur_line(self, t):
        for lid, (a, b, k) in self.SCHED.items():
            if k == 'line' and a <= t < b: return lid
    def talking(self, lid, t): return lid is not None and self.SPAN[lid][0] <= t <= self.SPAN[lid][1]+.05
    def u_of(self, k, t): a, b, _ = self.SCHED[k]; return (t-a)/(b-a)
    def ex(self, t, lid, who, base):
        e = dict(base); be = base.get('eyes', 'open')
        e['eyes'] = anim.eyes_at(self.BLINK, t, be) if be in ('open', 'angry') else be
        if lid is not None and self.LINFO[lid][0] == who and self.talking(lid, t):
            e['mouth'] = anim.mouth_at(self.TRACK[lid], t, base.get('mouth', 'flat')) if base.get('mouth') != 'scream' else 'scream'
        elif base.get('mouth') not in ('scream', 'o', 'frown', 'smirk', 'grin', 'smile'): e['mouth'] = 'flat'
        return e
    def sub_image(self, t):
        lid = self.cur_line(t)
        if lid is None:
            for l2 in self.LINFO:
                if self.SPAN[l2][1] < t <= self.SPAN[l2][1]+.4: lid = l2
        if lid is None: return None
        ws = self.WORDS[lid]; who = self.LINFO[lid][0]; idx = 0
        for i, (w, a, b) in enumerate(ws):
            if t >= a-.05: idx = i
        groups = []; g = []
        for i, w in enumerate(ws):
            g.append(i)
            if len(g) >= 5 or w[0][-1] in '.!?,': groups.append(g); g = []
        if g: groups.append(g)
        grp = next(g for g in groups if idx in g)
        if t < ws[0][1]-.05: return None
        im = Image.new('RGBA', (W, HH), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        text = ' '.join(ws[i][0] for i in grp); tw = dr.textlength(text, font=FONT); x = (W-tw)/2; y = 940
        for i in grp:
            w, a, b = ws[i]; col = SUBCOL[who] if a <= t < b+.05 else (255, 255, 255)
            dr.text((x, y), w, font=FONT, fill=col, stroke_width=8, stroke_fill=(10, 6, 6)); x += dr.textlength(w+' ', font=FONT)
        return np.asarray(im, np.float32)/255
