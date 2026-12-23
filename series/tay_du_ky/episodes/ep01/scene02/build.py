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
from dialogue import Timeline, lerp, ease, clampf, walk
import acting
TL = Timeline(LINES, DUR, AUD, beats_after={'l7': [('wind', 2.2)], 'l11': [('boot', 1.4)], 'l28': [('throw', 1.1)]}, head=[('open', 2.2)], tail=[('end', 1.4)], prefix='s2_')
SCHED = TL.SCHED; END_T = TL.END_T; LINFO = TL.LINFO; SPAN = TL.SPAN; WORDS = TL.WORDS; TRACK = TL.TRACK; BLINK = TL.BLINK
cur_line = TL.cur_line; talking = TL.talking; sub_image = TL.sub_image; ex = TL.ex
KIND = {'l1': ('dizzy', 'neutral'), 'l2': ('confused', 'neutral'), 'l3': ('panic', 'neutral'), 'l4': ('shock', 'neutral'), 'l5': ('joy', 'shock'), 'l6': ('confused', 'joy'), 'l7': ('joy', 'shock'),
        'l8': ('shock', 'plead'), 'l9': ('panic', 'shock'), 'l10': ('plead', 'panic'), 'l11': ('rage', 'plead'), 'l12': ('sys', 'shock'), 'l13': ('confused', 'neutral'), 'l14': ('sys', 'confused'),
        'l15': ('smug', 'neutral'), 'l16': ('sys', 'confused'), 'l17': ('scheme', 'neutral'), 'l18': ('sys', 'rage'), 'l19': ('joy', 'neutral'), 'l20': ('sys', 'rage'), 'l21': ('rage', 'neutral'),
        'l22': ('sys', 'rage'), 'l23': ('smug', 'neutral'), 'l24': ('sys', 'smug'), 'l25': ('scheme', 'neutral'), 'l26': ('sys', 'shock'), 'l27': ('rage', 'neutral'), 'l28': ('sys', 'rage'),
        'l29': ('joy', 'rage'), 'l30': ('smug', 'joy')}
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
    speaker = LINFO[lid][0] if lid else None; speaking = talking(lid, t) if lid else False
    env = TL.env_at(t, lid); widx = TL.word_idx(t, lid); fxs = {}; shake_extra = 0; punch = 0.0
    def act(base, who):
        nonlocal shake_extra, punch
        b = {k: v for k, v in base.items() if not (k in ('eyes', 'brow', 'sweat') and not (k == 'eyes' and v in ('dots', 'closed', 'x', 'happy')))}
        kk = KIND.get(lid, ('neutral', 'neutral')); kind = kk[0] if speaker == who else kk[1]
        if kind == 'sys': kind = 'neutral'
        isspk = speaker == who and speaking
        e, fx, sk, pu = acting.perform(kind, t, isspk, env if speaker == who else 0, b, widx)
        if speaker == who:
            e = TL.ex(t, lid, who, e); shake_extra = max(shake_extra, sk if isspk else 0); punch += pu*math.exp(-(t-SCHED[lid][0])*7)
        fxs[who] = fx; return e
    eT = act(S['tang'], 'minh'); eM = act(S['monk'], 'monk')
    S['shake'] = max(S['shake'], shake_extra); z = z*(1+punch); fc = clampf(z, S['focus'])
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
    for who, fx in fxs.items():
        hx = S['tx'] if who == 'minh' else S['mx']
        if who == 'monk' and S['mx'] < -200: continue
        hy = 880-(2.52*125 if who == 'minh' else 2.13*100); sc = (125 if who == 'minh' else 100)/125
        if S['tang'].get('pose') in ('fall', 'sit') and who == 'minh': hy += 120
        for k in fx: items.append((lambda cr, x, y, s, k=k: acting.fx_draw(cr, k, x, y, s, t), hx, hy, sc))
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
