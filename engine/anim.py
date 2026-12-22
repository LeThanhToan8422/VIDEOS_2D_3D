"""Lip-sync + blink: Vietnamese text/word timings -> per-frame expression overrides."""
import unicodedata, random

def _base(ch):
    d = unicodedata.normalize('NFD', ch.lower())
    return d[0] if d else ''
# vowel -> viseme. Marks matter: ă â -> A, ê -> E, ô ơ -> O, ư -> U
_MAP = {'a': 'vA', 'e': 'vE', 'i': 'vE', 'y': 'vE', 'o': 'vO', 'u': 'vU'}
def vowel_visemes(word):
    seq = []
    for ch in word.lower():
        nf = unicodedata.normalize('NFD', ch); b = nf[0]
        if ch == 'ư': v = 'vU'
        elif ch in 'ơô': v = 'vO'
        elif b in _MAP: v = _MAP[b]
        elif b in 'mbp': v = 'vM'
        else: continue
        if not seq or seq[-1] != v: seq.append(v)
    return seq or ['vA']

def build_track(words):
    """words: [(text, t0, t1)] seconds -> sorted list of (t0, t1, viseme) segments; gaps = closed mouth."""
    segs = []
    for text, t0, t1 in words:
        vs = vowel_visemes(text); d = (t1-t0)/len(vs)
        for i, v in enumerate(vs): segs.append((t0+i*d, t0+(i+1)*d, v))
    return segs

def mouth_at(segs, t, rest='smile'):
    for a, b, v in segs:
        if a <= t < b: return v
    return rest

def blink_times(dur, seed=1, gap=(2.2, 4.8)):
    r = random.Random(seed); t = r.uniform(.8, 2.0); out = []
    while t < dur: out.append(t); t += r.uniform(*gap)
    return out

def eyes_at(blinks, t, eyes='open', blen=.14):
    return 'closed' if any(b <= t < b+blen for b in blinks) else eyes

def expr_at(segs, blinks, t, base):
    e = dict(base); e['mouth'] = mouth_at(segs, t, base.get('mouth', 'smile')) if segs else e.get('mouth')
    e['eyes'] = eyes_at(blinks, t, base.get('eyes', 'open')); return e
