import sys, pathlib, math, json, os, random
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); AUD = str(HERE/'audio')
FR = str(paths.work('ep01', 'scene03', 'frames'))
import numpy as np, cv2, cairo
from PIL import Image, ImageDraw, ImageFont
import lighting
from stage import *
from characters import *
from bg import H, rrect, ell, fs, poly
from dialogue import Timeline, lerp, ease, clampf, walk
import acting
from lines import LINES
FPS = 24
DUR = json.load(open(AUD+'/dur.json'))
TL = Timeline(LINES, DUR, AUD, beats_after={'l1': [('spit', 1.1)], 'l18': [('quest', 2.4)], 'l30': [('thunder', 1.4)]}, head=[('open', 1.6)], tail=[('end', 1.4)])
S_ = TL.SCHED; END_T = TL.END_T
# acting: line -> (speaker kind, listener kind)
KIND = {'l1': ('joy', 'neutral'), 'l2': ('shock', 'plead'), 'l3': ('plead', 'confused'), 'l4': ('confused', 'plead'), 'l5': ('plead', 'confused'), 'l6': ('panic', 'plead'), 'l7': ('plead', 'shock'),
        'l8': ('shock', 'plead'), 'l9': ('plead', 'panic'), 'l10': ('panic', 'plead'), 'l11': ('plead', 'rage'), 'l12': ('smug', 'confused'), 'l13': ('confused', 'smug'), 'l14': ('rage', 'shock'),
        'l15': ('rage', 'shock'), 'l16': ('sys', 'shock'), 'l17': ('rage', 'neutral'), 'l18': ('sys', 'rage'), 'l19': ('confused', 'neutral'), 'l20': ('sys', 'smug'), 'l21': ('smug', 'neutral'),
        'l22': ('sys', 'shock'), 'l24': ('sys', 'panic'), 'l25': ('sys', 'panic'), 'l26': ('panic', 'neutral'), 'l27': ('sys', 'shock'), 'l28': ('rage', 'neutral'), 'l29': ('sys', 'sad'),
        'l30': ('sad', 'neutral'), 'l31': ('sys', 'deadpan'), 'l32': ('shock', 'neutral'), 'l33': ('sys', 'deadpan')}
TX, MX, OX = 1000, 600, 1480
def cup(cr, x, y, s, tilt):
    cr.save(); cr.translate(x, y); cr.rotate(tilt); cr.scale(s, s)
    rrect(cr, -26, -30, 52, 56, 8); fs(cr, H('#F2F2F2'), 5); cr.set_source_rgba(.5, .8, 1, .9); cr.rectangle(-22, -18, 44, 14); cr.fill(); ell(cr, 34, -2, 13, 15); fs(cr, None, 5); cr.restore()
def bag(cr, x, y, s, rot=0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    ell(cr, 0, 6, 56, 46); fs(cr, H('#4E7DC4'), 5); rrect(cr, -18, -50, 36, 20, 6); fs(cr, H('#3A5E99'), 5)
    cr.new_path(); cr.move_to(-30, 8); cr.curve_to(-10, 24, 10, 24, 30, 8); cr.set_source_rgba(0, 0, 0, .35); cr.set_line_width(4); cr.stroke(); cr.restore()
def spray(cr, sx, sy, s, u, dirn):
    rr = random.Random(5)
    for k in range(46):
        sp = rr.uniform(.8, 1.6); a = rr.uniform(-.35, .25); v = u*sp
        x = sx+dirn*v*520*s/1.0*math.cos(a); y = sy-40*s+math.sin(a)*v*200*s+v*v*180*s*rr.uniform(.6, 1.2)
        r = rr.uniform(6, 13)*s
        ell(cr, x, y, r, r*.8); cr.set_source_rgba(.65, .88, 1, max(0, 1-u*.7)); cr.fill_preserve(); cr.set_source_rgba(.15, .3, .55, .8); cr.set_line_width(2); cr.stroke()
def bolt(cr, t):
    x = 1100; cr.new_path(); cr.move_to(x, 0)
    for k in range(1, 9): cr.line_to(x+((-1)**k)*random.Random(int(t*30)+k).uniform(40, 120), k*125)
    cr.set_source_rgb(1, 1, .8); cr.set_line_width(18); cr.stroke_preserve(); cr.set_source_rgb(1, 1, 1); cr.set_line_width(6); cr.stroke()

def state(t):
    lid = TL.cur_line(t); S = dict(lid=lid, zoom=1.25, focus=(800, 700), tx=TX, mx=MX, orb=0, tang=dict(pose='stand'), monk=dict(pose='stand'), cup=False, spray=0, bag=None, quest=0, prob=None, flash=0, fade=0, hud=False, bolt=False)
    u = lambda k: TL.u_of(k, t)
    if t >= S_['l16'][0]: S['orb'] = ease((t-S_['l16'][0])/.7)
    S['hud'] = t >= S_['quest'][0] if 'quest' in S_ else False
    # --- opening: Tang sips tea, monk walks in carrying the bag
    if t < S_['l1'][0]:
        uu = u('open'); S.update(zoom=lerp(1.1, 1.3, uu), focus=(800, 700), cup=True); S['mx'] = lerp(120, MX, ease(uu))
        S['tang'] = dict(pose='stand', eyes='happy', mouth='smile', ht=-.25, brow=(.1, .5)); S['monk'] = dict(pose=walk(t, 6) if uu < .85 else 'stand', eyes='open', mouth='smile')
        S['bag'] = (S['mx']+130, 725, 0); return S
    sp, ls = None, None
    if lid in KIND: ks, kl = KIND[lid]; who = TL.LINFO[lid][0]
    if lid == 'l1':
        uu = u('l1'); S.update(zoom=lerp(1.25, 1.45, uu), focus=(lerp(760, 880, uu), 720), cup=uu > .55)
        S['bag'] = (MX+130, 725, 0)
        S['tang'] = dict(pose='stand', eyes='happy' if uu < .7 else 'shock', mouth='smile', ht=-.2 if uu < .7 else 0, brow=(.1, .5) if uu < .7 else (.6, -1))
    elif lid is not None and int(lid[1:]) in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13) or lid in ('l14', 'l15'):
        n = int(lid[1:]); who = TL.LINFO[lid][0]; uu = u(lid)
        if who == 'minh': S.update(zoom=lerp(1.5, 1.7, uu), focus=(TX-20, 700))
        else: S.update(zoom=lerp(1.5, 1.7, uu), focus=(MX+30, 740))
        if n >= 12 and who == 'minh': S['zoom'] += .1
    elif lid in ('l16', 'l18', 'l20', 'l22', 'l24', 'l25', 'l27', 'l29', 'l31', 'l33'):
        uu = u(lid); S.update(zoom=lerp(1.45, 1.6, uu), focus=(OX-120, 650))
    elif lid in ('l17', 'l19', 'l21', 'l26', 'l28', 'l30', 'l32'):
        uu = u(lid); S.update(zoom=lerp(1.5, 1.75, uu), focus=(TX+60, 700))
    # beats
    if t >= S_['spit'][0] and t < S_['spit'][1]:
        uu = u('spit'); S.update(zoom=lerp(1.3, 1.5, uu), focus=(800, 700), spray=uu, cup=True, bag=(MX+130, 725+uu*160, uu*2))
        S['tang'] = dict(pose='shrug', eyes='shock', mouth='scream', ht=.2, sweat=1); S['monk'] = dict(pose='stand', eyes='shock', mouth='o', sweat=2)
    elif t >= S_['quest'][0] and t < S_['quest'][1]:
        uu = u('quest'); S.update(zoom=1.25, focus=(1150, 650), quest=ease(min(1, uu*2.5)))
    elif t >= S_['thunder'][0] and t < S_['thunder'][1]:
        uu = u('thunder'); S.update(zoom=1.25, focus=(1000, 640), bolt=uu > .25, flash=1.0 if .22 < uu < .42 or .5 < uu < .56 else 0)
        S['tang'] = dict(pose='stand', eyes='x', mouth='scream', brow=(.5, -1)); S['monk'] = dict(pose='stand', eyes='shock', mouth='o')
    elif t >= S_['end'][0]:
        uu = u('end'); S.update(zoom=1.25, focus=(1100, 650), fade=ease(uu)); S['tang'] = dict(pose='stand', eyes='dots', mouth='flat', sweat=1)
    if t >= S_['quest'][1]: S['quest'] = 0; S['hud'] = True
    if lid is not None: S['_ks'], S['_kl'] = KIND[lid]
    if S['hud'] and t >= S_['quest'][1]: S['questmini'] = True
    # probabilities
    if lid == 'l22': S['prob'] = ('97,8%', 'XÁC SUẤT BỊ YÊU QUÁI BẮT')
    if lid == 'l24': S['prob'] = ('RẤT CAO', 'BỊ ĐÁNH ĐẬP / TRÓI / NẤU')
    if lid == 'l25': S['prob'] = ('2,2%', 'XÁC SUẤT TỬ VONG')
    return S

def frame(t):
    S = state(t); lid = S['lid']; z0 = S['zoom']
    speaker = TL.LINFO[lid][0] if lid else None; speaking = TL.talking(lid, t) if lid else False
    env = TL.env_at(t, lid); widx = TL.word_idx(t, lid); ks, kl = (S.get('_ks'), S.get('_kl')) if lid else (None, None)
    shake = 0; punch = 1.0; fxs = {}
    def act(base, who, kind_s, kind_l):
        nonlocal shake, punch
        isspk = (speaker == who) and speaking
        kind = kind_s if speaker == who else kind_l
        if kind is None or kind == 'sys': kind = 'neutral'
        e, fx, sk, pu = acting.perform(kind, t, isspk, env if speaker == who else 0, base, widx)
        if speaker == who and lid:
            e = TL.ex(t, lid, who, e)
            shake = max(shake, sk if isspk else 0); pu_ = pu*math.exp(-(t-S_[lid][0])*7); punch += pu_
        else: e['mouth'] = base.get('mouth', 'flat') if base.get('mouth') != 'flat' else e['mouth'] if e.get('mouth') in ('smirk', 'grin', 'smile', 'frown', 'o') else 'flat'
        fxs[who] = fx
        return e
    # staged poses override gestures when staging specified explicitly
    tb = dict(S['tang']); mb = dict(S['monk'])
    eT = act(tb, 'minh', ks if lid and TL.LINFO[lid][0] == 'minh' else None, (kl if lid and TL.LINFO[lid][0] != 'minh' else None))
    eM = act(mb, 'monk', ks if lid and TL.LINFO[lid][0] == 'monk' else None, (kl if lid and TL.LINFO[lid][0] != 'monk' and lid and TL.LINFO[lid][0] != 'sys' else (kl if lid else None)))
    if S.get('cup'): eT['pose'] = 'stand'
    z = z0*punch; fc = clampf(z, S['focus'])
    chars = [(tang, S['tx'], 125, eT, dict(staff=True)), (little_monk, S['mx'], 100, eM, dict(bao=False))]
    if S['orb'] > .02:
        eo = dict(mouth='talk', mop=.3+.4*env) if (speaker == 'sys' and speaking) else dict(mouth='flat')
        chars.insert(0, (system_orb, OX, 85*S['orb'], eo, dict(_dy=-330+math.sin(t*3)*14, _ns=True)))
    acc = shot('courtyard', chars, z, fc, feet=900)
    if shake:
        r = random.Random(int(t*FPS)); acc = cv2.warpAffine(acc, np.array([[1, 0, r.uniform(-1, 1)*shake], [0, 1, r.uniform(-1, 1)*shake]], np.float32), (W, HH), borderMode=cv2.BORDER_REFLECT)
    items = []
    if S['cup']:
        items.append((lambda cr, x, y, s: cup(cr, x, y, s, -.9 if not S['spray'] else -.3), S['tx']+70, 900-2.15*125, 1.2))
    if S['bag']: items.append((lambda cr, x, y, s: bag(cr, x, y, s*.9, S['bag'][2]), S['bag'][0], S['bag'][1], 1.0))
    if S['spray']: items.append((lambda cr, x, y, s: spray(cr, x, y, s, S['spray'], -1), S['tx']-30, 900-2.0*125, 1.0))
    # emote FX above heads
    for who, fx in fxs.items():
        if not fx: continue
        hx = S['tx'] if who == 'minh' else S['mx']; hy = 900-(2.52*125 if who == 'minh' else 2.13*100); sc = (125 if who == 'minh' else 100)/125
        if (who == 'minh' and (speaker == 'minh' or kl)) or (who == 'monk'):
            for k in fx:
                items.append((lambda cr, x, y, s, k=k: acting.fx_draw(cr, k, x, y, s, t), hx, hy, sc))
    if items: acc = acting.blend(acc, acting.overlay_world(items, z, fc))
    # HUD
    def hud(cr):
        if S['quest']:
            q = S['quest']; cr.save(); cr.translate(W/2, 360); cr.scale(.3+.7*q, .3+.7*q); cr.translate(-W/2, -360)
            hud_panel2(cr, 520, 120, 880, 460, 'MAIN QUEST 001', ['TÂY THIÊN THỈNH KINH', 'Nhiệm vụ chính – Bắt buộc', '- Đi đến Tây Thiên.', '- Thu thập chân kinh.', '- Duy trì đội thỉnh kinh.', '- Hoàn thành hành trình được chỉ định.', 'Trạng thái: CHƯA HOÀN THÀNH'], R=27, warn=False); cr.restore()
        elif S.get('questmini'):
            hud_panel2(cr, 40, 30, 520, 150, 'MAIN QUEST 001', ['Tây Thiên thỉnh kinh', 'Chưa hoàn thành'], R=20)
        if S['prob']:
            big, sub = S['prob']; a = .5+.5*math.sin(t*14)
            cr.select_font_face('Verdana', 0, 1); cr.set_font_size(120); ext = cr.text_extents(big); x = W/2-ext.width/2
            cr.move_to(x, 330); cr.text_path(big); cr.set_source_rgb(.1, 0, 0); cr.set_line_width(16); cr.stroke_preserve(); cr.set_source_rgb(1, .15+.35*a, .15); cr.fill()
            cr.set_font_size(36); e2 = cr.text_extents(sub); cr.move_to(W/2-e2.width/2, 385); cr.text_path(sub); cr.set_source_rgb(0, 0, 0); cr.set_line_width(8); cr.stroke_preserve(); cr.set_source_rgb(1, 1, 1); cr.fill()
        if S['bolt']: bolt(cr, t)
    acc = acting.blend(acc, acting.screen_layer(hud))
    if S['flash']: acc = acc*(1-.85)+.85
    si = TL.sub_image(t)
    if si is not None: acc = acc*(1-si[..., 3:4])+si[..., :3]*si[..., 3:4]
    if t < .4: acc = acc*ease(t/.4)
    if S['fade']: acc = acc*(1-S['fade'])
    return np.clip(acc, 0, 1)

def render(i):
    f = frame(i/FPS); Image.fromarray((f*255).astype(np.uint8)).save(f'{FR}/{i:05d}.png'); return i
if __name__ == '__main__':
    os.makedirs(FR, exist_ok=True); N = int(END_T*FPS)
    if sys.argv[1] == 'info': print(END_T, N, {k: tuple(round(x, 1) for x in v[:2]) for k, v in S_.items() if v[2] == 'beat'})
    elif sys.argv[1] == 'test':
        for tt in sys.argv[2:]: render(int(float(tt)*FPS))
    else:
        from multiprocessing import Pool
        a, b = int(sys.argv[1]), int(sys.argv[2])
        with Pool(10) as p:
            for k in p.imap_unordered(render, range(a, min(b, N)), chunksize=4): pass
