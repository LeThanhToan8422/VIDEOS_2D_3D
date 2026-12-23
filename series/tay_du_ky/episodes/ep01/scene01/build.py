import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
AUD = str(HERE/'audio')
FR = str(paths.work('ep01', 'scene01', 'frames'))
import lighting, characters
import sys, math, wave, random, json, numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from stage import *
from characters import *
from bg import H, rrect, ell, fs, poly
import anim
import acting
FPS = 24
# ---------------- voice lines ----------------
LINES = {
 'm1': 'Được rồi! Chỉ cần thêm một dòng code nữa là hoàn thành!',
 'm4': 'Nếu tao mà xuyên vào cái thế giới này, tao sẽ cải tổ toàn bộ. Thiên Đình nào gây khó dễ? Tao kiện lên tận Ngọc Hoàng!',
 'm5': 'Ủa? Cái đéo gì đây?',
 'm6': 'Thoát! Thoát ra! Ê, ai đang chạy chương trình này?!',
 'm7': 'Khoan! Tao chưa đồng ý điều khoản sử dụng!',
 'm8': 'Mẹ ơiiiiiii!',
}
FILES = {'m1': AUD+'/s1_m1.wav', 'm4': AUD+'/s1_m4.wav', 'm5': AUD+'/s1_m5.wav', 'm6': AUD+'/s1_m6.wav', 'm7': AUD+'/s1_m7.wav', 'm8': AUD+'/s1_m8.wav'}
# tight timeline: staging below is authored in OLD time; NEW keypoints follow the (tightened) voice lengths
_D = json.load(open(AUD+'/dur.json')); _d = lambda k: _D['s1_'+k]
START = {'m1': 1.8}
START['m4'] = START['m1']+_d('m1')+1.2
_a = START['m4']+_d('m4')+.4; START['m5'] = _a+2.4; START['m6'] = START['m5']+_d('m5')+.65
START['m7'] = START['m6']+_d('m6')+1.2; START['m8'] = START['m7']+4.0
END_T = START['m8']+3.6
OLD = [0, 1.8, 8.0, 20.0, 22.4, 25.6, 32.6, 37.4, 41.0]
NEW = [0, 1.8, START['m4'], _a, START['m5'], START['m6'], START['m7'], START['m8'], END_T]
def to_old(t): return float(np.interp(t, NEW, OLD))
def to_new(o): return float(np.interp(o, OLD, NEW))
LK = {'m1': 'joy', 'm4': 'smug', 'm5': 'confused', 'm6': 'panic', 'm7': 'plead', 'm8': 'panic'}
def readwav(p):
    w = wave.open(p); n = w.getnframes(); sr = w.getframerate(); d = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)/32768
    if w.getnchannels() > 1: d = d.reshape(-1, w.getnchannels()).mean(1)
    return d, sr
VOICE = {}
for k, p in FILES.items():
    d, sr = readwav(p); nz = np.where(np.abs(d) > .02)[0]; a, b = nz[0]/sr, nz[-1]/sr
    VOICE[k] = (d, sr, a, b)
def words_for(k):
    d, sr, a, b = VOICE[k]; ws = LINES[k].split(); wts = []
    for w in ws:
        base = len(w.strip('.,!?')); extra = 3 if w[-1] in '.!?' else 1.5 if w[-1] == ',' else 0
        wts.append((w, base+1, extra))
    tot = sum(x[1]+x[2] for x in wts); t = START[k]+a; span = b-a; out = []
    for w, bw, ex in wts:
        d_ = span*bw/tot; out.append((w, t, t+d_)); t += d_+span*ex/tot
    return out
WORDS = {k: words_for(k) for k in LINES}
TRACK = {k: anim.build_track(WORDS[k]) for k in LINES}
ALLTRACK = sorted(sum(TRACK.values(), []))
ALLW = sorted(sum(WORDS.values(), []), key=lambda x: x[1])
BLINK = anim.blink_times(END_T, 4)
ENV_ = {k: acting.envelope(FILES[k]) for k in LINES}
def speaking(t): return any(START[k]+VOICE[k][2] <= t <= START[k]+VOICE[k][3] for k in LINES)

# ---------------- subtitles ----------------
FONT = ImageFont.truetype('C:/Windows/Fonts/verdanab.ttf', 54)
def chunks():
    out = []
    for k in sorted(LINES, key=lambda k: START[k]):
        cur = []
        for w in WORDS[k]:
            cur.append(w)
            if len(cur) >= 5 or w[0][-1] in '.!?,':
                out.append(cur); cur = []
        if cur: out.append(cur)
    return out
CH = chunks()
def sub_image(t):
    for ch in CH:
        if ch[0][1]-.05 <= t <= ch[-1][2]+.35:
            im = Image.new('RGBA', (W, HH), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
            text = ' '.join(w for w, _, _ in ch); tw = dr.textlength(text, font=FONT); x = (W-tw)/2; y = 930
            for w, a, b in ch:
                col = (255, 214, 60) if a <= t < b+.05 else (255, 255, 255)
                dr.text((x, y), w, font=FONT, fill=col, stroke_width=8, stroke_fill=(10, 6, 6))
                x += dr.textlength(w+' ', font=FONT)
            return np.asarray(im, np.float32)/255
    return None

# ---------------- camera / acting ----------------
def lerp(a, b, u): return a+(b-a)*max(0, min(1, u))
def ease(u): u = max(0, min(1, u)); return u*u*(3-2*u)
def state(t):
    """returns dict: zoom, focus, pan, minh expr, pose, lift, tilt, shake, white, alert, card"""
    S = dict(occ=0, zoom=1.0, focus=(960, 540), pan=0, pose='stand', eyes='open', mouth='smile', brow=(0, 0), sweat=0, lift=0, tilt=None, shake=0, white=0, alert=0, card=0, x=700, black=0)
    if t < 1.8:
        S.update(black=1-ease((t-1.0)/.7), zoom=1.25, focus=(860, 560), pose='type', x=740, occ=1); return S
    if t < 8.0:
        u = (t-1.8)/6.2; S.update(zoom=lerp(1.25, 1.5, ease(u)), focus=(lerp(860, 820, u), lerp(560, 520, u)), pose='type', eyes='open', brow=(.1, .3), x=740, occ=1)
    elif t < 20.0:
        u = (t-8.0)/12; S.update(zoom=lerp(1.3, 1.5, ease(u)), focus=(lerp(900, 760, u), lerp(580, 470, u)), pose='hips' if t < 14 else 'point', eyes='open', brow=(.15, .9), mouth='smirk', x=700)
        if 12.0 <= t < 14.2: S.update(zoom=lerp(1.9, 2.2, (t-12)/2.2), focus=(991, 450), pose='point', x=700)   # cut-in on the monitor
    elif t < 22.4:
        u = (t-20.0)/2.4; S.update(zoom=lerp(2.0, 1.8, u), focus=(991, 450), pose='stand', eyes='open', brow=(.3, -.3), alert=1, mouth='o', x=700)
    elif t < 32.4:
        u = (t-22.4)/10; S.update(zoom=lerp(1.4, 1.75, ease(u)), focus=(780, 560), pose='type' if int(t*6) % 2 == 0 else 'headhold', eyes='shock', brow=(.35, -.6), sweat=2, shake=3+u*6, alert=.6)
        S['white'] = lerp(0, .25, u)
    elif t < 37.2:
        u = (t-32.4)/4.8; S.update(zoom=lerp(1.2, 1.0, ease(u)), focus=(960, 540), pose='cheer', eyes='shock', brow=(.4, -.8), sweat=2, shake=4+u*10, white=lerp(.25, .75, u), lift=ease(u)*260, tilt=u*2.6, x=700+u*120)
    else:
        u = (t-37.2)/.5; S.update(zoom=1.0, focus=(960, 540), pose='fall', eyes='shock', white=lerp(.75, 1.0, u), lift=260, tilt=2.6)
    return S

def fly(t, acc):
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH); cr = cairo.Context(sf); u = (t-32.4)/4.8
    objs = [('chair', 1250, 700, 1.0), ('mug', 400, 800, .9), ('slipper', 1500, 850, 1.1), ('slipper', 250, 600, 1.0), ('paper', 1650, 450, 1.0), ('mug', 1450, 300, .8), ('paper', 350, 300, 1.0)]
    tx, ty = 960, 380
    for i, (k, x0, y0, sc) in enumerate(objs):
        lag = i*.05; v = ease(max(0, (u-lag)/(1-lag))); x = lerp(x0, tx, v*.55); y = lerp(y0, ty, v*.55)-math.sin(v*math.pi)*120
        ang = v*(5+i)*(1 if i % 2 else -1); cr.save(); cr.translate(x, y); cr.rotate(ang); sc_ = sc*lerp(1, .75, v); cr.scale(sc_, sc_)
        if k == 'chair':
            rrect(cr, -45, -70, 90, 80, 14); fs(cr, H('#2B3C74'), 5); rrect(cr, -60, 10, 120, 24, 8); fs(cr, H('#2B3C74'), 5); rrect(cr, -5, 34, 10, 50, 3); fs(cr, H('#8A93A8'), 4)
        elif k == 'mug':
            rrect(cr, -28, -30, 56, 60, 8); fs(cr, H('#FAF3E6'), 5); cr.set_source_rgb(*H('#E8553D')); cr.rectangle(-26, -10, 52, 14); cr.fill(); ell(cr, 36, 0, 14, 16); fs(cr, None, 5)
            for j in range(4): ell(cr, -10+j*9, -52-j*9, 6, 6); cr.set_source_rgba(.45, .27, .15, .85); cr.fill()
        elif k == 'slipper':
            ell(cr, 0, 0, 70, 28); fs(cr, H('#3E7BD6'), 5); ell(cr, 18, -6, 40, 16); fs(cr, H('#F2F2F2'), 4)
        else:
            poly(cr, [(-40, -50), (40, -46), (36, 50), (-44, 46)], H('#FAFAFA'), 4)
            for j in range(4): cr.new_path(); cr.move_to(-26, -28+j*18); cr.line_to(24, -28+j*18); cr.set_source_rgba(.3, .3, .4, .6); cr.set_line_width(4); cr.stroke()
        cr.restore()
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(HH, W, 4).astype(np.float32)/255; al = a[..., 3:4]
    rgb = np.where(al > 1e-4, a[..., [2, 1, 0]]/np.maximum(al, 1e-4), 0)
    return acc*(1-al)+rgb*al

def frame(real, rnd=random.Random(1)):
    t = to_old(real); S = state(t)
    k_ = next((k for k in LINES if START[k] <= real < START[k]+VOICE[k][3]+.35), None)
    spk = k_ is not None and speaking(real)
    kind = LK[k_] if k_ else ('shock' if 20.0 <= t < 22.4 else 'panic' if 22.4 <= t < 37.2 else 'neutral')
    env = 0.0
    if spk:
        ii = int((real-START[k_])*FPS); ev = ENV_[k_]; env = float(ev[ii]) if 0 <= ii < len(ev) else 0.0
    widx = sum(1 for w in WORDS[k_] if real >= w[1]) if k_ else 0
    base = dict(eyes=S['eyes'], brow=S['brow'], sweat=S['sweat'], mouth=S['mouth'], pose=S['pose'])
    if kind != 'neutral':
        for kk_ in ('eyes', 'brow', 'sweat'): base.pop(kk_)
    e, fx_, sk_, pu_ = acting.perform(kind, real, spk, env, base, widx)
    if e.get('eyes') in ('open', 'angry'): e['eyes'] = anim.eyes_at(BLINK, real, e['eyes'])
    if spk: e['mouth'] = anim.mouth_at(ALLTRACK, real, e.get('mouth', 'flat')) if base['mouth'] != 'scream' else 'scream'
    elif str(e.get('mouth', '')).startswith('v'): e['mouth'] = 'o'
    if S['tilt'] is not None: e['tilt'] = S['tilt']
    if spk: S['shake'] = max(S['shake'], sk_); S['zoom'] = S['zoom']*(1+pu_*math.exp(-(real-START[k_])*7))
    kw = dict(mug=False)
    sx = sy = 0
    if S['shake']:
        r = random.Random(int(t*FPS)); sx, sy = r.uniform(-1, 1)*S['shake'], r.uniform(-1, 1)*S['shake']
    ft = 880 - S['lift'] + (math.sin(t*14)*5 if S['lift'] else 0)
    acc = shot('lab', [(minh, S['x'], 150, e, kw)], S['zoom'], (S['focus'][0], S['focus'][1]), pan=S['pan'], feet=ft, post_fx=True, occlude=[('mid', (600, 600, 1000, 688))] if S['occ'] else ())
    if fx_ and S['white'] < .6:
        hy = 880-S['lift']-2.52*150+(70 if S['pose'] in ('type',) else 0)
        items = [((lambda cr, x, y, sc, k=k: acting.fx_draw(cr, k, x, y, sc, real)), S['x'], hy, 1.2) for k in fx_]
        rgb, al = acting.overlay_world(items, S['zoom'], S['focus'], S['pan']); acc = acc*(1-al)+rgb*al
    if sx or sy: acc = cv2.warpAffine(acc, np.array([[1, 0, sx], [0, 1, sy]], np.float32), (W, HH), borderMode=cv2.BORDER_REFLECT)
    if S['alert']:
        a = S['alert']; pulse = .5+.5*math.sin(t*10)
        red = np.zeros_like(acc); red[..., 0] = 1
        acc = acc*(1-.18*a*pulse)+red*.18*a*pulse
        if 20.0 <= t < 24.5:
            im = Image.new('RGBA', (W, HH), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
            f1 = ImageFont.truetype('C:/Windows/Fonts/consolab.ttf', 44); f2 = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 30)
            dr.rectangle((240, 700, 1680, 900), fill=(20, 0, 0, 215), outline=(255, 50, 50, 255), width=5)
            if int(t*5) % 2 == 0 or t > 21: dr.text((280, 715), 'UNKNOWN PROTOCOL DETECTED', font=f1, fill=(255, 70, 70, 255))
            dr.text((280, 790), 'External connection established.', font=f2, fill=(255, 190, 190, 255))
            dr.text((280, 835), 'HOST COMPATIBILITY: 100%   TRANSFER INITIATED...', font=f2, fill=(255, 190, 190, 255))
            ov = np.asarray(im, np.float32)/255; acc = acc*(1-ov[..., 3:4])+ov[..., :3]*ov[..., 3:4]
    if 32.4 <= t < 37.2: acc = fly(t, acc)
    if 32.2 <= t < 35.5:
        im = Image.new('RGBA', (W, HH), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        f1 = ImageFont.truetype('C:/Windows/Fonts/consolab.ttf', 52); txt = 'HOST SELECTED: TANG SANZANG.'
        tw = dr.textlength(txt, font=f1); dr.rectangle(((W-tw)/2-30, 120, (W+tw)/2+30, 210), fill=(0, 25, 40, 215), outline=(60, 230, 255, 255), width=4)
        dr.text(((W-tw)/2, 135), txt, font=f1, fill=(90, 240, 255, 255))
        ov = np.asarray(im, np.float32)/255; acc = acc*(1-ov[..., 3:4])+ov[..., :3]*ov[..., 3:4]
    si = sub_image(real)
    if si is not None and S['white'] < .95: acc = acc*(1-si[..., 3:4])+si[..., :3]*si[..., 3:4]
    if S['white'] > 0:
        w_ = S['white']*(0.9+.1*math.sin(t*18)) if t < 37.2 else S['white']
        acc = acc*(1-w_)+w_
    if S['black'] > 0: acc = acc*(1-S['black'])
    if t < 1.8:   # title card on black
        pass
    return np.clip(acc, 0, 1)

def title_card(t, acc):
    if t >= 1.8: return acc
    im = Image.new('RGBA', (W, HH), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    f = ImageFont.truetype('C:/Windows/Fonts/verdanab.ttf', 64); f2 = ImageFont.truetype('C:/Windows/Fonts/verdanab.ttf', 36)
    a = 1.0 if t < 1.0 else max(0, 1-(t-1.0)/.7)
    s1 = 'TÂY DU KÝ: ĐƯỜNG TĂNG 4.0'; s2 = 'Mùa 1 – Tập 01'
    for s, ff, y, col in ((s1, f, 450, (255, 214, 60)), (s2, f2, 550, (255, 255, 255))):
        tw = dr.textlength(s, font=ff); dr.text(((W-tw)/2, y), s, font=ff, fill=col+(int(255*a),), stroke_width=5, stroke_fill=(0, 0, 0, int(255*a)))
    ov = np.asarray(im, np.float32)/255
    base = np.zeros_like(acc) if t < 1.0 else acc*(1-max(0, 1-(t-1.0)/.7)) if False else acc
    return acc*(1-ov[..., 3:4])+ov[..., :3]*ov[..., 3:4]

def render(i):
    t = i/FPS; f = title_card(t, frame(t)); Image.fromarray((f*255).astype(np.uint8)).save(f'{FR}/{i:05d}.png'); return i

if __name__ == '__main__':
    os.makedirs(FR, exist_ok=True)
    N = int(END_T*FPS)
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        import time
        for tt in (0.5, 5, 12, 21, 28, 34, 38.5):
            t0 = time.time(); i = int(tt*FPS); render(i); print(tt, time.time()-t0)
    else:
        from multiprocessing import Pool
        a, b = int(sys.argv[1]), int(sys.argv[2])
        with Pool(10) as p:
            for k in p.imap_unordered(render, range(a, min(b, N)), chunksize=4): pass
