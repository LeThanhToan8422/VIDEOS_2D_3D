import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
AUD = str(HERE/'audio')
FR = str(paths.work('ep01', 'scene02', 'frames'))
import lighting, characters
sys.path.insert(0, str(HERE))
import sys, math, wave, random, json, os, numpy as np, cairo, cv2
from PIL import Image, ImageDraw, ImageFont
from stage import *
from characters import *
from bg import H, rrect, ell, fs, poly
import anim
from lines import LINES, VOICE
FPS = 24
DUR = json.load(open(AUD+'/dur.json'))
# ---------- schedule ----------
SEQ = [('beat', 'open', 3.2)]
for lid, who, sub, say, p in LINES:
    SEQ.append(('line', lid, DUR[lid]+p))
    if lid == 'l7': SEQ.append(('beat', 'wind', 3.4))
    if lid == 'l11': SEQ.append(('beat', 'boot', 2.0))
    if lid == 'l28': SEQ.append(('beat', 'throw', 1.1))
SEQ.append(('beat', 'end', 1.6))
SCHED = {}; t = 0.0
for k, i, d in SEQ: SCHED[i] = (t, t+d, k); t += d
END_T = t
LINFO = {lid: (who, sub, say) for lid, who, sub, say, p in LINES}
def readwav(p):
    w = wave.open(p); n = w.getnframes(); sr = w.getframerate(); d = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)/32768; return d, sr
SPAN = {}; WORDS = {}
for lid in LINFO:
    d, sr = readwav(f'{AUD}/s2_{lid}.wav'); nz = np.where(np.abs(d) > .02)[0]; a, b = nz[0]/sr, nz[-1]/sr
    t0 = SCHED[lid][0]; SPAN[lid] = (t0+a, t0+b)
    ws = LINFO[lid][1].replace('...', '').split(); wts = []
    for w in ws:
        base = max(1, len(w.strip('.,!?:')))+1; extra = 3 if w[-1] in '.!?' else 1.5 if w[-1] in ',:' else 0; wts.append((w, base, extra))
    tot = sum(x[1]+x[2] for x in wts); tt = t0+a; out = []
    for w, bw, ex in wts:
        dd = (b-a)*bw/tot; out.append((w, tt, tt+dd)); tt += dd+(b-a)*ex/tot
    WORDS[lid] = out
TRACK = {lid: anim.build_track([(w.strip('.,!?:'), a, b) for w, a, b in WORDS[lid]]) for lid in LINFO}
BLINK = anim.blink_times(END_T, 7)
def cur_line(t):
    for lid, (a, b, k) in SCHED.items():
        if k == 'line' and a <= t < b: return lid
def talking(lid, t): return lid is not None and SPAN[lid][0] <= t <= SPAN[lid][1]+.05

# ---------- helpers ----------
def lerp(a, b, u): return a+(b-a)*max(0, min(1, u))
def ease(u): u = max(0, min(1, u)); return u*u*(3-2*u)
def clampf(z, f):
    return (min(max(f[0], W/2/z), W-W/2/z), min(max(f[1], HH/2/z), HH-HH/2/z))
FONT = ImageFont.truetype('C:/Windows/Fonts/verdanab.ttf', 54)
SUBCOL = {'minh': (255, 214, 60), 'monk': (255, 160, 200), 'sys': (90, 235, 255)}
def sub_image(t):
    lid = cur_line(t)
    if lid is None: 
        for l2 in LINFO:
            if SPAN[l2][1] < t <= SPAN[l2][1]+.4 : lid = l2
    if lid is None: return None
    ws = WORDS[lid]; who = LINFO[lid][0]
    # chunk the line into <=5 word groups and show the group of the current word
    idx = 0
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

def ex(t, lid, who, base):
    """expression dict for a character: viseme while this character speaks, blink always"""
    e = dict(base); e['eyes'] = anim.eyes_at(BLINK, t, base.get('eyes', 'open')) if base.get('eyes', 'open') in ('open', 'angry') else base.get('eyes', 'open')
    if lid is not None and LINFO[lid][0] == who and talking(lid, t):
        e['mouth'] = anim.mouth_at(TRACK[lid], t, base.get('mouth', 'flat')) if base.get('mouth') not in ('scream',) else 'scream'
    elif base.get('mouth') not in ('scream', 'o', 'frown', 'smirk', 'grin', 'smile'): e['mouth'] = 'flat'
    return e
def walk(t, rate=5): return 'walk_a' if int(t*rate) % 2 == 0 else 'walk_b'

# ---------- bun ----------
def draw_bun(cr, x, y, s=1.0, steam=True):
    ell(cr, x, y, 34*s, 28*s); fs(cr, (1, .98, .94), 4)
    ell(cr, x-9*s, y-9*s, 12*s, 8*s); cr.set_source_rgba(1, 1, 1, .7); cr.fill()
    cr.new_path(); cr.move_to(x-6*s, y-26*s); cr.curve_to(x-14*s, y-10*s, x-12*s, y+6*s, x-4*s, y+14*s); cr.set_source_rgba(.75, .65, .55, .7); cr.set_line_width(3); cr.stroke()
    cr.new_path(); cr.move_to(x+10*s, y-26*s); cr.curve_to(x+6*s, y-10*s, x+8*s, y+6*s, x+14*s, y+14*s); cr.stroke()
    if steam:
        for k in (-1, 1): cr.new_path(); cr.move_to(x+k*10*s, y-34*s); cr.curve_to(x+k*22*s, y-50*s, x+k*0, y-62*s, x+k*12*s, y-80*s); cr.set_source_rgba(1, 1, 1, .6); cr.set_line_width(5); cr.stroke()

def overlay_world(items, zoom, focus, pan=0):
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH); cr = cairo.Context(sf)
    for fn, wx, wy, s in items:
        sx, sy = (wx-focus[0]-pan)*zoom+W/2, (wy-focus[1])*zoom+HH/2; fn(cr, sx, sy, s*zoom)
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(HH, W, 4).astype(np.float32)/255; al = a[..., 3:4]
    return np.where(al > 1e-4, a[..., [2, 1, 0]]/np.maximum(al, 1e-4), 0), al

def hud(cr_fn):
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH); cr = cairo.Context(sf); cr_fn(cr)
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(HH, W, 4).astype(np.float32)/255; al = a[..., 3:4]
    return np.where(al > 1e-4, a[..., [2, 1, 0]]/np.maximum(al, 1e-4), 0), al

# ---------- direction ----------
def scene_state(t):
    lid = cur_line(t); S = {'lid': lid}
    # defaults
    S.update(zoom=1.2, focus=(960, 600), shake=0, tx=1300, mx=1000, ox=880, orb=0, tang=None, monk=None, bun=None, fade=0, hud=False, err=False, caption=False, monk_bao=True, hand_bun=False)
    A = lambda k: SCHED[k]
    def u_of(k): a, b, _ = SCHED[k]; return (t-a)/(b-a)
    # positions by phase
    if t < A('wind')[0]: S['tx'] = 800; S['mx'] = 520
    elif t < A('wind')[1]: S['tx'] = lerp(800, 1300, ease(u_of('wind'))); S['mx'] = lerp(520, 1000, ease(u_of('wind')))
    else: S['tx'] = 1300; S['mx'] = 1000
    if t >= A('boot')[0]: S['mx'] = lerp(1000, 1790, ease(u_of('boot'))) if t < A('boot')[1] else 1790
    if t >= A('boot')[0]: S['orb'] = ease((t-A('boot')[0])/1.2)
    S['hud'] = t >= A('boot')[0]
    # ---------------- per segment ----------------
    if t < A('l1')[0]:
        u = u_of('open'); S.update(zoom=lerp(1.0, 1.25, ease(u)), focus=(lerp(960, 800, u), lerp(560, 700, u)), tang=dict(pose='fall', eyes='closed', mouth='flat'), caption=True, mx=-400)
    elif lid == 'l1':
        u = u_of('l1'); S.update(zoom=lerp(1.35, 1.55, u), focus=(790, 770), tang=dict(pose='fall', eyes='closed', mouth='flat', brow=(0, -.4)), mx=-400)
    elif lid == 'l2':
        S.update(zoom=1.6, focus=(770, 700), tang=dict(pose='sit', eyes='open', mouth='vO', brow=(.4, -.5)), mx=-400)
    elif lid == 'l3':
        S.update(zoom=lerp(1.7, 1.95, u_of('l3')), focus=(770, 650), shake=2.5, tang=dict(pose='headhold', eyes='shock', mouth='vO', brow=(.4, -.7), sweat=2), mx=-400)
    elif lid == 'l4':
        S.update(zoom=1.3, focus=(780, 680), tang=dict(pose='shrug', eyes='shock', mouth='vE', brow=(.4, -.7), sweat=2), mx=-400)
    elif lid == 'l5':
        u = u_of('l5'); S['mx'] = lerp(-100, 520, ease(min(1, u*1.25)))
        S.update(zoom=1.15, focus=(lerp(800, 700, u), 650), tang=dict(pose='stand', eyes='open', mouth='flat', brow=(.3, .2)))
        S['monk'] = dict(pose=('run_a' if int(t*7) % 2 == 0 else 'run_b') if u < .8 else 'stand', eyes='open', mouth='vA', brow=(.2, .3))
    elif lid == 'l6':
        S.update(zoom=lerp(1.35, 1.45, u_of('l6')), focus=(680, 650), tang=dict(pose='point', eyes='open', mouth='vA', brow=(.3, .2)), monk=dict(pose='stand', eyes='open', mouth='smile'))
    elif lid == 'l7':
        S.update(zoom=lerp(1.35, 1.7, ease(u_of('l7'))), focus=(lerp(700, 640, u_of('l7')), 650), tang=dict(pose='stand', eyes='shock', mouth='flat', brow=(.3, -.5), sweat=1), monk=dict(pose='pray', eyes='open', mouth='vA', brow=(.2, .5)))
    elif t < A('wind')[1] and t >= A('wind')[0]:
        u = u_of('wind'); S.update(zoom=lerp(1.2, 1.5, ease(u)), focus=(lerp(900, 1400, ease(u)), 640), tang=dict(pose=walk(t, 5), eyes='dots', mouth='flat'), monk=dict(pose=walk(t, 4), eyes='open', mouth='smile'))
    elif lid == 'l8':
        S.update(zoom=lerp(1.5, 1.65, u_of('l8')), focus=(1430, 640), tang=dict(pose='stand', eyes='open', mouth='vO', brow=(.4, -.6), sweat=1), monk=dict(pose='stand', eyes='open', mouth='smile'))
    elif lid == 'l9':
        u = u_of('l9'); S.update(zoom=lerp(1.5, 2.1, ease(u)), focus=(1430, 600), shake=3+u*8, tang=dict(pose='tantrum', eyes='shock', mouth='scream', brow=(.5, -.9), sweat=2), monk=dict(pose='stand', eyes='shock', mouth='o'))
    elif lid == 'l10':
        S.update(zoom=1.3, focus=(1160, 680), tang=dict(pose='stand', eyes='shock', mouth='flat', brow=(.4, -.6)), monk=dict(pose='kneel', eyes='open', mouth='vA', brow=(.3, .8)))
    elif lid == 'l11':
        S.update(zoom=lerp(1.4, 1.55, u_of('l11')), focus=(1250, 660), shake=2, tang=dict(pose='tantrum', eyes='angry', mouth='vA', brow=(.4, .9)), monk=dict(pose='kneel', eyes='open', mouth='flat'))
    elif t >= A('boot')[0] and t < A('boot')[1]:
        u = u_of('boot'); S.update(zoom=lerp(1.25, 1.1, u), focus=(1000, 600), tang=dict(pose='stand', eyes='shock', mouth='o', brow=(.4, -.7)), monk=dict(pose=walk(t, 5) if u < .8 else 'stand', eyes='open', mouth='flat'))
    elif lid is not None and int(lid[1:]) >= 12 and t < A('throw')[0]:
        n = int(lid[1:]); who = LINFO[lid][0]; u = u_of(lid)
        orbfocus = (1000, 560); tfocus = (1230, 650)
        S['monk'] = dict(pose='stand', eyes='open', mouth='flat'); S['mx'] = 1790
        if who == 'sys':
            S.update(zoom=lerp(1.45, 1.6, u), focus=orbfocus)
            S['tang'] = dict(pose={16: 'shrug', 18: 'shrug', 20: 'shrug', 22: 'cross', 24: 'cross', 26: 'point', 12: 'stand', 14: 'stand', 28: 'point'}.get(n, 'stand'), eyes='open', mouth='flat', brow=(.1, .2))
            if n in (16, 18, 20): S['err'] = True
        else:
            S.update(zoom=lerp(1.5, 1.65, u), focus=tfocus)
            tt = {13: dict(pose='stand', eyes='open', brow=(.3, .0)), 15: dict(pose='hips', eyes='open', brow=(.2, .6)), 17: dict(pose='hips', eyes='smug', brow=(.1, .8)), 19: dict(pose='cheer', eyes='happy', brow=(.3, .8)),
                  21: dict(pose='tantrum', eyes='angry', brow=(.4, .9)), 23: dict(pose='cross', eyes='smug', brow=(.1, .9), mouth='smirk'), 25: dict(pose='cross', eyes='smug', brow=(.1, .9)),
                  27: dict(pose='point', eyes='shock', brow=(.4, -.6), sweat=1), 30: dict(pose='shrug', eyes='happy', brow=(.2, .5), mouth='smile')}[n]
            tt.setdefault('mouth', 'flat'); S['tang'] = tt
        if n == 26 or n >= 27 and t < A('throw')[0]: S['hand_bun'] = t >= SCHED['l26'][0]+1.0
        S['sysE'] = dict(mouth='talk', mop=.35+.35*math.sin(t*22)) if (who == 'sys' and talking(lid, t)) else dict(mouth='flat')
    elif t >= A('throw')[0] and t < A('throw')[1]:
        u = u_of('throw'); S.update(zoom=1.3, focus=(1400, 640), tang=dict(pose='tantrum', eyes='angry', mouth='flat', brow=(.4, .9)), monk=dict(pose='stand', eyes='open', mouth='smile'), mx=1790)
        S['bun'] = (lerp(1300+190, 1790, u), lerp(880-270, 840, u*u)-math.sin(u*math.pi)*180); S['monk_bao'] = False
    elif lid in ('l29', 'l30'):
        S['mx'] = 1790; S['monk_bao'] = True
        if lid == 'l29':
            S.update(zoom=lerp(1.5, 1.7, u_of('l29')), focus=(1620, 660), tang=dict(pose='stand', eyes='open', mouth='flat'), monk=dict(pose='cheer', eyes='happy', mouth='vA', brow=(.2, .8)))
        else:
            u = u_of('l30'); S.update(zoom=lerp(1.5, 1.2, ease(u)), focus=(lerp(1300, 1450, u), 650), tang=dict(pose='shrug', eyes='happy', brow=(.2, .5), mouth='smile'), monk=dict(pose='cheer' if int(t*3) % 2 else 'stand', eyes='happy', mouth='smile'))
    else:   # end
        S.update(zoom=1.15, focus=(1450, 650), tang=dict(pose='stand', eyes='happy', mouth='smile'), monk=dict(pose='stand', eyes='happy', mouth='smile'), mx=1790, fade=ease(u_of('end')))
    if S.get('tang') is None: S['tang'] = dict(pose='stand', eyes='open', mouth='flat')
    if S.get('monk') is None: S['monk'] = dict(pose='stand', eyes='open', mouth='flat')
    if t >= SCHED['throw'][1]: S['monk_bao'] = True
    elif t >= SCHED['throw'][0]: S['monk_bao'] = False
    else: S['monk_bao'] = False
    return S

def frame(t):
    S = scene_state(t); lid = S['lid']
    z = S['zoom']; fc = clampf(z, S['focus'])
    eT = ex(t, lid, 'minh', S['tang']); eM = ex(t, lid, 'monk', S['monk'])
    if S['shake']:
        pass
    chars = []
    chars.append((tang, S['tx'], 125, eT, dict(staff=True)))
    mk = dict(bao=bool(S['monk_bao']))
    if S['mx'] > -300: chars.append((little_monk, S['mx'], 100, eM, mk))
    if S['orb'] > .02:
        eo = dict(S.get('sysE', dict(mouth='flat')))
        bob = math.sin(t*3)*14
        chars.append((system_orb, S['ox'], 85*S['orb'], eo, dict(_dy=-330+bob, _ns=True)))
    chars.sort(key=lambda c: 0 if c[0] is system_orb else 1)
    me = dict(eT); me['pose'] = 'stand'
    mir = (1580, 600, 138, tang, me, dict(staff=True))
    acc = shot('temple_morning', chars, z, fc, feet=880, mirror=mir)
    if S['shake']:
        r = random.Random(int(t*FPS)); acc = cv2.warpAffine(acc, np.array([[1, 0, r.uniform(-1, 1)*S['shake']], [0, 1, r.uniform(-1, 1)*S['shake']]], np.float32), (W, HH), borderMode=cv2.BORDER_REFLECT)
    # bun overlays
    items = []
    if S['hand_bun']: items.append((lambda cr, x, y, s: draw_bun(cr, x, y, s*1.5), S['tx']+1.4*125*1.0+10, 880-1.9*125, 1.0))
    if S['bun']: items.append((lambda cr, x, y, s: draw_bun(cr, x, y, s*1.5, False), S['bun'][0], S['bun'][1], 1.0))
    if items:
        rgb, al = overlay_world(items, z, fc); acc = acc*(1-al)+rgb*al
    # HUD
    if S['hud']:
        def d(cr):
            hud_panel2(cr, 50, 40, 560, 150, 'WESTWARD SYSTEM', ['Trạng thái: ĐÃ ĐĂNG NHẬP', 'Ký chủ: Đường Tăng (lỗi tên)'], R=21)
            if S['err']: hud_panel2(cr, 620, 40, 720, 120, 'YÊU CẦU KHÔNG HỢP LỆ', ['Mã lỗi: 403 – Ký chủ đừng mơ'], R=24, warn=True)
        rgb, al = hud(d); a_ = al*min(1, max(0, (t-SCHED['boot'][0])/.5)); acc = acc*(1-a_)+rgb*a_
    if S['caption'] and t < 3.0:
        im = Image.new('RGBA', (W, HH), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); f2 = ImageFont.truetype('C:/Windows/Fonts/verdanab.ttf', 42)
        dr.text((70, 70), 'Chùa cổ – Buổi sáng', font=f2, fill=(255, 255, 255, int(255*min(1, (3.0-t)/.6, t/.5))), stroke_width=6, stroke_fill=(0, 0, 0, int(255*min(1, (3.0-t)/.6, t/.5))))
        ov = np.asarray(im, np.float32)/255; acc = acc*(1-ov[..., 3:4])+ov[..., :3]*ov[..., 3:4]
    si = sub_image(t)
    if si is not None: acc = acc*(1-si[..., 3:4])+si[..., :3]*si[..., 3:4]
    if t < .5: acc = acc*ease(t/.5)
    if S['fade'] > 0: acc = acc*(1-S['fade'])
    return np.clip(acc, 0, 1)

def render(i):
    f = frame(i/FPS); Image.fromarray((f*255).astype(np.uint8)).save(f'{FR}/{i:05d}.png'); return i

if __name__ == '__main__':
    os.makedirs(FR, exist_ok=True); N = int(END_T*FPS)
    if sys.argv[1] == 'info': print(END_T, N, {k: v[:2] for k, v in SCHED.items() if v[2] == 'beat'})
    elif sys.argv[1] == 'test':
        for tt in sys.argv[2:]: render(int(float(tt)*FPS))
    else:
        from multiprocessing import Pool
        a, b = int(sys.argv[1]), int(sys.argv[2])
        with Pool(10) as p:
            for k in p.imap_unordered(render, range(a, min(b, N)), chunksize=4): pass
