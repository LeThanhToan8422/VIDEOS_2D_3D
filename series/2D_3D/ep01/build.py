"""Tập 1: render nền 3D (Blender) rồi ghép nhân vật 2D, hiệu ứng, phụ đề, tiếng.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   xuất khung xem thử"""
import sys, math, wave, random, subprocess, pathlib, shutil
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo, cv2
from PIL import Image, ImageDraw, ImageFont
import plan as P, chars
from lines import LINES, SHOW

W, H, FPS, SR = P.W, P.H, P.FPS, 48000      # VieNeu ghi 48 kHz
BLENDER = r'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
BG = P.WORK/'bg'
OUT = HERE.parent/'output'/'ep01_FULL.mp4'; OUT.parent.mkdir(exist_ok=True)
FONT = 'C:/Windows/Fonts/arialbd.ttf'
cv2.setNumThreads(2)

def load(i):
    w = wave.open(str(P.WORK/'voice'/f's{i:02d}.wav')); assert w.getframerate() == SR
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
CLIPS = [load(i) for i in range(P.N)]

def words(i):
    """phụ đề 1-2 từ, chia thời gian theo số ký tự (dấu câu được nghỉ thêm)"""
    w = SHOW.get(i, LINES[i]).split(); groups = []
    while w:
        n = 1 if w[0][-1] in '.,:!?' or len(w) == 1 else 2
        groups.append(' '.join(w[:n])); w = w[n:]
    cost = [len(g)+(5 if g[-1] in '.,:!?' else 0) for g in groups]; total = sum(cost); t = P.START[i]; out = []
    for g, c in zip(groups, cost):
        d = P.DUR[i]*c/total; out.append((g.strip('.,:'), t, t+d)); t += d
    return out
CAPS = [c for i in range(P.N) for c in words(i)]

def loud(t):
    for i in range(P.N):
        if P.START[i] <= t < P.START[i]+P.DUR[i]:
            n = int((t-P.START[i])*SR); s = CLIPS[i][max(0, n-1000):n+1000]
            return float(np.sqrt((s**2).mean())) if len(s) else 0.0
    return 0.0

def mouth_of(t):
    v = loud(t); return 'open' if v > .09 else ('half' if v > .035 else 'flat')

# ---------------------------------------------------------------- nhân vật lên nền
def actors_layer(cr, t, eye, tgt, fov):
    seen = []
    for a in P.actors(t):
        p = P.project(a['pos'], eye, tgt, fov)
        if p and p[2] > 1.0: seen.append((p, a))
    for (x, y, z, ppm), a in sorted(seen, key=lambda s: -s[0][2]):
        k = a['h']*ppm/100.0
        if y-110*k > H or y < -40 or x+60*k < 0 or x-60*k > W: continue
        wet = a.get('wet')
        if a.get('wet') is None: wet = False
        if a['act'] not in ('sit',) and not wet and a['pos'][2] > P.RIVER+1:     # bóng đổ
            cr.save(); cr.translate(x, y); cr.scale(k, k*.22); cr.new_path(); cr.arc(0, 0, 26, 0, 2*math.pi); cr.set_source_rgba(.08, .02, .05, .58); cr.fill(); cr.restore()
        sink = (36+3*math.sin(t*5+a['phase']*9))*k if wet else 0
        cr.save(); cr.translate(x, y+sink); cr.translate(0, -50*k); cr.rotate(a['lean']); cr.translate(0, 50*k); cr.scale(k*(-1 if a['flip'] else 1), k)
        if wet: cr.rectangle(-90, -200, 180, 200-sink/k); cr.clip()
        cr.push_group()
        turn = a['turn']
        if turn is None:                                          # đang đi thì nhìn theo hướng đi (bờ đông) trên màn hình
            turn = 0.0
            if a['act'] in ('march', 'walk', 'drum', 'baton'):
                q = P.project(P.add(a['pos'], (1.0, 0, 0)), eye, tgt, fov)
                if q: turn = max(-1.0, min(1.0, (q[0]-x)/(a['h']*ppm*.25)))
        falling = a['act'] == 'fall'
        chars.draw(cr, a['who'], t, a['act'], a['expr'], a['phase'], a['mouth'] or (mouth_of(t) if a['talk'] else 'flat'), turn, nohat=falling)
        body = cr.pop_group()
        cr.save(); cr.translate(3.2, 2.0); cr.set_source_rgba(.12, .02, .2, .34); cr.mask(body); cr.restore()
        cr.set_source(body); cr.paint()
        g = cairo.LinearGradient(0, 4, 0, -62); g.add_color_stop_rgba(0, .22, .05, .1, .5); g.add_color_stop_rgba(1, .22, .05, .1, 0)
        cr.save(); cr.set_source(g); cr.mask(body); cr.restore()                   # tối dần về chân
        bb, gg, rr = mood(t)
        cr.save(); cr.set_source_rgba(min(1, rr*.9), gg*.55, bb*.45, .11); cr.mask(body); cr.restore()   # ám theo trời cảnh đó
        cr.save(); cr.set_operator(cairo.OPERATOR_OVER); cr.push_group()           # viền nắng mép trên-trái
        cr.set_source_rgba(1, .9, .6, .85); cr.mask(body)
        cr.set_operator(cairo.OPERATOR_DEST_OUT); cr.translate(.6, .6); cr.set_source_rgba(0, 0, 0, 1); cr.mask(body)
        cr.pop_group_to_source(); cr.paint_with_alpha(.45); cr.restore()
        cr.restore()
        if falling:                                                             # mũ tuột bay phía trên, vệt rơi
            chars_up = y-(128+22*abs(math.sin(a['phase']*7)))*k
            cr.save(); cr.translate(x+26*k*math.sin(a['phase']*9+1), chars_up); cr.scale(k, k); chars.lost_hat(cr, a['who'], 0, 0, t*5+a['phase']*4); cr.restore()
            for dx in (-30, 0, 30):
                cr.new_path(); cr.move_to(x+dx*k, y-120*k); cr.line_to(x+dx*k, y-(168+dx)*k)
                cr.set_source_rgba(1, 1, 1, .7); cr.set_line_width(max(3, 2.6*k)); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        if wet:                                                                  # gợn nước quanh người
            for j in range(3):
                u = (t*.9+j/3) % 1
                cr.save(); cr.translate(x, y-2*k); cr.scale(1, .26); cr.new_path(); cr.arc(0, 0, k*(22+40*u), 0, 2*math.pi); cr.restore()
                cr.set_source_rgba(.9, .97, 1, .9*(1-u)); cr.set_line_width(max(2, 2.4*k)); cr.stroke()
        u = a['splash']/.8
        if 0 <= u < 1:                                                          # cú chạm nước: cột nước và giọt văng
            r = random.Random(int(a['phase']*100))
            for j in range(26):
                an = -math.pi/2+r.choice((-1, 1))*r.uniform(.45, 1.3); v = r.uniform(70, 170)*k       # văng sang hai bên, không che mặt
                px = x+math.cos(an)*v*u; py = y+math.sin(an)*v*u+120*k*u*u
                cr.new_path(); cr.arc(px, py, max(3, min(15, r.uniform(2, 5)*k)*(1-u*.6)), 0, 2*math.pi)
                cr.set_source_rgba(.93, .98, 1, 1-u*u); cr.fill_preserve(); chars.col(cr, '#1d5f9c', .7*(1-u)); cr.set_line_width(2); cr.stroke()

def burst(cr, x, y, r, fill='#ffe14a', n=12, a=1.0):
    for i in range(n*2):
        an = i*math.pi/n; rr = r if i % 2 == 0 else r*.45
        (cr.move_to if i == 0 else cr.line_to)(x+rr*math.cos(an), y+rr*math.sin(an))
    cr.close_path(); chars.col(cr, fill, a); cr.fill_preserve(); chars.col(cr, chars.INK, a); cr.set_line_width(7); cr.stroke()

def mark(cr, s, x, y, sz, fill):
    """chữ hiệu ứng viền đậm, giữa tại (x, y)"""
    cr.select_font_face('Arial', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(sz)
    cr.new_path(); cr.move_to(x-cr.text_extents(s).x_advance/2, y); cr.text_path(s)
    chars.col(cr, chars.INK); cr.set_line_width(sz*.2); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve(); chars.col(cr, fill); cr.fill()

def sway_gauge(cr, t, pr, x):
    """thước đo biên độ đu: hai vạch đỉnh - đáy và mũi tên hai đầu, lớn dần thấy được"""
    bell = 1-(x/P.HALF)**2; mid = -1.6*bell; amp = P.sway_amp(t)*bell
    hi, lo, now = pr((x, -2.3, mid+amp)), pr((x, -2.3, mid-amp)), pr((x, -2.3, P.deck(x, t)))
    if not (hi and lo and now) or lo[1]-hi[1] < 24: return
    for p in (hi, lo):
        cr.set_dash([22, 14]); cr.new_path(); cr.move_to(p[0]-130, p[1]); cr.line_to(p[0]+130, p[1])
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(9); cr.stroke(); cr.set_dash([])
    for w, c in ((22, chars.INK), (11, '#ffd23f')):
        cr.new_path(); cr.move_to(hi[0], hi[1]); cr.line_to(lo[0], lo[1])
        for p, d in ((hi, 1), (lo, -1)): cr.move_to(p[0]-30, p[1]+34*d); cr.line_to(p[0], p[1]); cr.line_to(p[0]+30, p[1]+34*d)
        chars.col(cr, c); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.new_path(); cr.arc(now[0], now[1], 19, 0, 2*math.pi); chars.col(cr, '#ff3320'); cr.fill_preserve(); cr.set_source_rgb(1, 1, 1); cr.set_line_width(6); cr.stroke()

def newspaper(cr, t):
    """tờ báo 1831 bật lên sau khi cầu sập"""
    u = (t-P.CRACK2-.75)/.28
    if u < 0: return
    cr.save(); cr.translate(W/2, 690); cr.rotate(-.07+.5*(1-P.ease_out(u))); k = .2+.8*P.ease_out(u); cr.scale(k, k)
    cr.rectangle(-362, -232, 744, 488); cr.set_source_rgba(0, 0, 0, .35); cr.fill()
    cr.rectangle(-380, -250, 744, 488); chars.col(cr, '#f6ecd2'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()
    def line(s, y, sz):
        cr.select_font_face('Times New Roman', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(sz)
        cr.move_to(-8-cr.text_extents(s).x_advance/2, y); chars.col(cr, chars.INK); cr.show_text(s)
    line('TIN NƯỚC ANH · 1831', -178, 50); line('CẦU TREO SẬP!', -52, 92); line('Lính đi đều bước qua', 32, 58)
    cr.new_path()
    for y in (86, 122, 158, 194): cr.move_to(-330, y); cr.line_to(314-(60 if y == 194 else 0), y)
    chars.col(cr, '#8d836b'); cr.set_line_width(11); cr.stroke(); cr.restore()

def fx_layer(cr, t, eye, tgt, fov):
    i, k = P.seg(t)
    pr = lambda p: P.project(p, eye, tgt, fov)
    # tiếng dậm của đội đi đều: vòng bụi ngay dưới chân, đúng nhịp
    if i in (2, 4, 5, 6, 8, 9):
        ph = (t*chars.P_RUNG*2) % 1.0
        for a in P.actors(t):
            if a['act'] not in ('march', 'drum', 'baton'): continue
            p = pr(a['pos'])
            if not p: continue
            x, y, z, ppm = p
            if ph < .45:
                u = ph/.45
                for s in (-1, 1):
                    cr.new_path(); cr.arc(x+s*ppm*(.35+.55*u), y-ppm*.08*u, ppm*(.10+.12*u), 0, 2*math.pi); cr.set_source_rgba(1, .9, .7, .26*(1-u)); cr.fill()
    # cầu đu ngày càng mạnh: đo ngay trên hình
    if i == 5:
        lead = next(a['pos'] for a in P.actors(t) if a['who'] == 'hung')
        sway_gauge(cr, t, pr, lead[0]-2.0)
    if i == 9: newspaper(cr, t)
    if i == 11 and t > P.CRACK+.1:                                    # đội vừa lên bờ giật mình
        for j, a in enumerate(x for x in P.actors(t) if x['who'].startswith(('binh', 'blue'))):
            p = pr((a['pos'][0], a['pos'][1], a['pos'][2]+a['h']*1.18))
            if p: mark(cr, '?!' if j % 2 else '!', p[0], p[1]+10*math.sin(t*14+j), p[3]*.62, '#ffd23f')
    # xích đu: đánh dấu độ cao từng lượt đẩy, lượt sau cao hơn lượt trước
    if i == 7:
        t0 = P.at(7, 0); n = 0
        while True:
            tp = t0+(n+.25)/.8
            if tp > t or n > 5: break
            an = P.swing_angle(tp)
            p = pr((P.SWING[0]+P.SWING_LEN*math.sin(an), P.SWING[1], P.SWING_TOP-P.SWING_LEN*math.cos(an)))
            if p:
                cr.set_dash([16, 12]); cr.new_path(); cr.move_to(p[0]-150, p[1]); cr.line_to(p[0], p[1]); cr.set_source_rgb(1, 1, 1); cr.set_line_width(7); cr.stroke(); cr.set_dash([])
                cr.new_path(); cr.arc(p[0], p[1], 40, 0, 2*math.pi); chars.col(cr, '#ffd23f'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(5); cr.stroke()
                cr.select_font_face('Arial', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(52); cr.move_to(p[0]-14, p[1]+18); cr.show_text(str(n+1))
            n += 1
        a = P.swing_angle(t); av = P.swing_angle(t+.03)-a
        if a < -.05 and av > 0:
            p = pr((P.SWING[0]-P.SWING_LEN+.6, P.SWING[1], 1.15))
            if p: burst(cr, p[0], p[1], p[3]*.4); mark(cr, 'ĐẨY!', p[0]-p[3]*.3, p[1]-p[3]*1.75, p[3]*.55, '#ffd23f')
    # chốt: tia lửa lúc gãy
    for c, pos, last in ((P.CRACK, (P.HALF-.55, -2.0, .4), 11), (P.CRACK2, (6.0, P.OY, 0.0), 9)):
        if 0 <= t-c < .45:
            p = pr(pos)
            if p: burst(cr, p[0], p[1], max(90, p[3]*1.3)*(.5+1.6*(t-c)), '#fff1b8', 13, 1-(t-c)/.45)
    if 0 <= t-P.CRACK < 1.6:                                     # mảng bụi gỗ lăn dọc chỗ gãy
        u = (t-P.CRACK)/1.6; r = random.Random(5)
        for j in range(22):
            x = P.HALF-r.uniform(.3, 26); p = pr((x+r.uniform(-1, 1), r.uniform(-2, 2), P.deck(x, t)+r.uniform(-.5, 2.5)*u))
            if p:
                cr.new_path(); cr.arc(p[0], p[1], max(6, p[3]*r.uniform(.35, .9)*(.4+u)), 0, 2*math.pi)
                cr.set_source_rgba(.93, .78, .58, .55*(1-u)); cr.fill()
    # căng dần ở con chốt trước khi gãy
    if (i == 11 and t < P.CRACK) or (i == 8 and k > .72):
        p = pr((P.HALF-.735, -1.72, .36))            # đúng chỗ vết nứt
        if p:
            u = (t*3) % 1
            cr.new_path(); cr.arc(p[0], p[1], p[3]*(.6+.5*u), 0, 2*math.pi); cr.set_source_rgba(1, .25, .15, .9*(1-u)); cr.set_line_width(14); cr.stroke()
            # mũi tên đỏ chỉ thẳng vào chốt, nhún theo nhịp
            ax, ay = p[0]-190-18*math.sin(t*9), p[1]-272-18*math.sin(t*9)
            cr.save(); cr.translate(ax, ay); cr.rotate(math.atan2(250, 175))
            cr.new_path()
            for n, (x, y) in enumerate(((0, -22), (95, -22), (95, -58), (185, 0), (95, 58), (95, 22), (0, 22))): (cr.move_to if n == 0 else cr.line_to)(x, y)
            cr.close_path(); cr.set_source_rgb(1, .2, .12); cr.fill_preserve(); cr.set_source_rgb(1, 1, 1); cr.set_line_width(9); cr.stroke(); cr.restore()

def cup(cr, x, y, s, t, grow, tip):
    """ly thuỷ tinh cao 100 đơn vị, đáy ở (x, y)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.rotate(tip*1.45)
    wave = grow*19*math.sin(2*math.pi*P.RUNG*t)*(1-tip)
    def glass():
        cr.new_path(); cr.move_to(-30, 0); cr.line_to(30, 0); cr.line_to(40, -100); cr.line_to(-40, -100); cr.close_path()
    glass(); cr.set_source_rgba(.85, .96, 1, .35); cr.fill()
    cr.save(); glass(); cr.clip()
    cr.new_path(); cr.move_to(-50, -60-wave); cr.curve_to(-18, -60-wave*.4, 16, -60+wave*1.1, 50, -60+wave); cr.line_to(50, 10); cr.line_to(-50, 10); cr.close_path()
    cr.set_source_rgba(.05, .55, .95, .95); cr.fill_preserve(); cr.set_source_rgb(.8, .95, 1); cr.set_line_width(5); cr.stroke(); cr.restore()
    glass(); chars.col(cr, chars.INK); cr.set_line_width(5); cr.stroke()
    cr.move_to(-27, -90); cr.line_to(-21, -14); cr.set_source_rgba(1, 1, 1, .75); cr.set_line_width(6); cr.stroke()
    if grow > .55 and tip < 1:                                  # giọt văng ra
        for j in range(9):
            u = (t*P.RUNG*2+j*.29) % 1; sg = -1 if j % 2 else 1
            cr.new_path(); cr.arc(sg*(34+40*u+j*2), -88-58*u+80*u*u, 5.5*(1-u*.5), 0, 2*math.pi); cr.set_source_rgba(.3, .75, 1, 1-u*.6); cr.fill()
    cr.restore()
    if tip > .3:                                                # vũng nước đổ
        cr.save(); cr.translate(x+62*s, y); cr.scale(1, .3); cr.new_path(); cr.arc(0, 0, 70*s*tip, 0, 2*math.pi); cr.restore(); cr.set_source_rgba(.1, .6, .95, .8); cr.fill()

# ---------------------------------------------------------------- chữ
_fc = {}
def font(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]

def text(d, s, y, sz, color=(255, 255, 255), stroke=12):
    w = d.textlength(s, font=font(sz))
    if w > W-90: sz = int(sz*(W-90)/w); w = d.textlength(s, font=font(sz))
    d.text(((W-w)/2, y), s, font=font(sz), fill=color, stroke_width=stroke, stroke_fill=(18, 10, 6))

def titles(img, t):
    d = ImageDraw.Draw(img); i, k = P.seg(t)
    counting = i == 12 and k > .45                      # chữ lớn đã hiện câu đếm thì không lặp ở phụ đề
    for s, a, b in CAPS:
        if a <= t < b and not (counting and s.lower().strip(' .,!') in ('một', 'hai', 'một hai', 'hai một')):
            pop = 1.0+.14*max(0.0, 1-(t-a)/.1)
            text(d, s, 1475-int(48*pop), int(96*pop), (255, 255, 255)); break
    if i == 9 and P.at(9, .12) < t < P.CRACK2+.75: text(d, '1831', 260, int(230*(1+.05*math.sin(t*5))), (255, 214, 60), 18)
    for c, a in ((P.CRACK, 'RẮC!'), (P.CRACK2, 'RẮC!')):
        if 0 <= t-c < .8: text(d, a, 640 if c == P.CRACK2 else 380, int(230*(1+.35*max(0, 1-(t-c)/.15))), (255, 82, 50), 20)
    if counting: text(d, 'MỘT, HAI, MỘT...', 330, 92, (255, 222, 70), 12)

# ---------------------------------------------------------------- ghép khung
def camera_speed(t):
    a = P.camera(max(0, t-.5/FPS)); b = P.camera(t+.5/FPS)
    p = P.camera(t)
    s0 = P.project(p[1], *a); s1 = P.project(p[1], *b)
    move = math.dist(a[0], b[0])
    return ((s1[0]-s0[0], s1[1]-s0[1]) if s0 and s1 else (0, 0)), move

def motion_blur(rgb, t):
    i, _ = P.seg(t); u = (t-P.SEG[i])/P.FLY
    if i == 0 or not 0 <= u < 1: return rgb
    (dx, dy), move = camera_speed(t)
    strength = math.sin(math.pi*u)*min(1.0, move/1.2)
    if strength < .15: return rgb
    out = rgb.astype(np.float32)
    n = 14
    for j in range(1, n):
        z = 1+.05*strength*j/n                   # nhoè toả tâm + theo hướng quét
        sx, sy = max(-70, min(70, dx*.7)), max(-70, min(70, dy*.7))
        M = np.float32([[z, 0, (1-z)*W/2+sx*j/n], [0, z, (1-z)*H/2+sy*j/n]])
        out += cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return (out/n).astype(np.uint8)

def mood(t):
    """hệ số màu (B, G, R): cầu càng đu càng lạnh và sầm; gãy rồi thì hoàng hôn; chuyện 1831 ngả ấm xưa"""
    i, _ = P.seg(t)
    if i == 9: return (.82, .98, 1.1)
    if i == 7: return (1.0, 1.0, 1.0)
    danger = P.clamp((P.sway_amp(t)-.1)/.7)*(1 if i >= 5 else 0)
    base = (1.0+.08*danger, 1-.2*danger, 1-.27*danger)
    dusk = P.ease((t-P.CRACK)/1.2)
    return tuple(P.lerp(a, b, dusk) for a, b in zip(base, (.78, .9, 1.09)))

def grade(bg, tint=(1.0, 1.0, 1.0)):
    """BGR nền 3D -> đậm màu hơn, tương phản hơn, chỗ sáng toả quầng"""
    small = cv2.resize(bg, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32)
    glow = cv2.GaussianBlur(np.clip(small-205, 0, None)*2.2, (0, 0), 9)
    glow = cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR)
    hsv = cv2.cvtColor(bg, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1]*.9, 0, 255)                     # nền dịu để nhân vật dẫn mắt
    x = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)/255
    x = x+.38*(x*x*(3-2*x)-x)                                  # đường cong chữ S
    return np.clip((x*255+glow*.55)*np.float32(tint), 0, 255).astype(np.uint8)

VIG = None
def depth(bg, t):
    """cảnh cận người: làm mờ phần xa phía trên để nhân vật nổi khỏi nền"""
    i, k = P.seg(t); eye, tgt, _ = P.camera(t)
    if i in (7, 9) or (i == 8 and k > .5) or math.dist(eye, tgt) > 13: return bg
    soft = cv2.GaussianBlur(bg, (0, 0), 4.0).astype(np.float32)
    w = np.clip((1250-np.arange(H, dtype=np.float32))/450, 0, 1)[:, None, None]
    return (bg*(1-w)+soft*w).astype(np.uint8)

def frame(f, bgdir=BG, chu=True):
    global VIG
    t = f/FPS
    bg = cv2.imread(str(bgdir/f'{f:05d}.jpg'))
    if bg is None: raise SystemExit(f'thiếu nền khung {f}')
    if bg.shape[1] != W: bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC)
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        VIG = (1-.22*np.clip((((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.68))**2)-.25, 0, 1))[..., None]
    buf = np.dstack([grade(depth(bg, t), mood(t)), np.full((H, W), 255, np.uint8)]).copy()
    surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    eye, tgt, fov = P.camera(t)
    actors_layer(cr, t, eye, tgt, fov); fx_layer(cr, t, eye, tgt, fov); surf.flush()
    rgb = np.ascontiguousarray(buf[..., 2::-1])
    rgb = motion_blur(rgb, t)
    for c in (P.CRACK, P.CRACK2):                               # loé sáng đúng lúc gãy
        if 0 <= t-c < .16: rgb = (rgb+(255.0-rgb)*.7*(1-(t-c)/.16)).astype(np.uint8)
    rgb = (rgb.astype(np.float32)*VIG).astype(np.uint8)
    img = Image.fromarray(rgb)
    if chu: titles(img, t)
    return img

# ---------------------------------------------------------------- tiếng
def soundtrack():
    out = np.zeros(int((P.TOTAL+1)*SR), np.float32); rng = np.random.default_rng(3)
    def add(t, x):
        n = max(0, int(t*SR)); x = x[:max(0, len(out)-n)]; out[n:n+len(x)] += x.astype(np.float32)
    def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
    for c, s in zip(CLIPS, P.START): add(s, c)
    def thump(v):
        tt, e = env(.16, 30); return v*np.sin(2*np.pi*68*tt)*e
    def lowpass(x, n): return np.convolve(x, np.ones(n)/n, mode='same')
    for i in range(1, P.N):                                   # tiếng vút khi máy bay chuyển đoạn
        tt = np.arange(int(P.FLY*SR))/SR; e = np.sin(np.pi*tt/P.FLY)**2
        add(P.SEG[i], .5*lowpass(rng.standard_normal(len(tt)), 24)*e)
    step = 1.0/(chars.P_RUNG*2)
    t = math.ceil(P.at(2, 0)/step)*step
    while t < P.CRACK:                                        # tiếng dậm đều
        i, _ = P.seg(t)
        if i in (2, 4, 5, 6, 8): add(t, thump(.30 if i in (5, 8) else .18))
        if i == 9 and t < P.CRACK2: add(t, thump(.24))
        t += step
    for j in range(int((P.at(9, 0)-P.at(5, .5))/.9)):         # dây cót két
        tt, e = env(.3, 9); add(P.at(5, .5)+j*.9, .05*np.sign(np.sin(2*np.pi*(150+60*tt)*tt))*e*np.sin(2*np.pi*23*tt))
    for c in (P.CRACK, P.CRACK2):
        tt, e = env(.45, 13); add(c, .75*rng.standard_normal(len(tt))*e); add(c, thump(.6))
        tt, e = env(1.4, 3); add(c+.2, .28*lowpass(rng.standard_normal(len(tt)), 60)*e*3)
    tt, e = env(.9, 5)                                        # tõm xuống nước
    add(P.CRACK+2.0, .5*lowpass(rng.standard_normal(len(tt)), 10)*e)
    beat = 60/112; notes = (220.0, 261.6, 329.6, 293.7, 220.0, 329.6, 392.0, 329.6)     # nhạc nền gảy nhẹ
    for j in range(int(P.TOTAL/(beat/2))):
        tt, e = env(.28, 14); f = notes[j % 8]
        add(j*beat/2, .035*(np.sin(2*np.pi*f*tt)+.4*np.sin(4*np.pi*f*tt))*e)
        if j % 4 == 0: tt2, e2 = env(.4, 9); add(j*beat/2, .06*np.sin(2*np.pi*f/2*tt2)*e2)
    return np.clip(out[:int(P.TOTAL*SR)], -1, 1)

def thumbnail(t=0.45):
    """ảnh bìa: khung đắt nhất, hai dòng chữ rất to – python build.py bia [giây]"""
    f = int(t*FPS); test = P.WORK/'bia'; shutil.rmtree(test, ignore_errors=True)
    subprocess.run([BLENDER, '-b', '-P', str(HERE/'scene3d.py'), '--', str(test), '100', str(f)], check=True, stdout=subprocess.DEVNULL)
    img = frame(f, test, chu=False); d = ImageDraw.Draw(img)
    text(d, 'CẤM', 80, 215, (255, 255, 255), 26); text(d, 'ĐI ĐỀU!', 305, 215, (255, 214, 40), 26)
    out = OUT.with_name('ep01_bia.jpg'); img.save(out, quality=93); print(out)

def main():
    args = sys.argv[1:]
    n = int(P.TOTAL*FPS)
    if args and args[0] == 'bia': thumbnail(*map(float, args[1:2])); return
    if args and args[0] == 'xem':
        marks = [int(float(a)*FPS) for a in args[1:]]; test = P.WORK/'xem'
        shutil.rmtree(test, ignore_errors=True)          # khung xem thử cũ sẽ bị Blender bỏ qua, phải dựng lại
        subprocess.run([BLENDER, '-b', '-P', str(HERE/'scene3d.py'), '--', str(test), '50', ','.join(map(str, marks))], check=True, stdout=subprocess.DEVNULL)
        for f in marks: frame(f, test).resize((270, 480), Image.LANCZOS).save(test/f'x{f:05d}.png')
        cells = [Image.open(test/f'x{f:05d}.png') for f in marks]
        cols = 7; rows = (len(cells)+cols-1)//cols
        sheet = Image.new('RGB', (cols*270, rows*480))
        for j, c in enumerate(cells): sheet.paste(c, ((j % cols)*270, (j//cols)*480))
        sheet.save(P.WORK/'xem.jpg', quality=92); print(P.WORK/'xem.jpg'); return
    print('dài', round(P.TOTAL, 1), 'giây,', n, 'khung')
    blog = P.WORK/'blender.log'
    with open(blog, 'w', encoding='utf-8', errors='replace') as out:
        r = subprocess.Popen([BLENDER, '-b', '-P', str(HERE/'scene3d.py'), '--', str(BG), '100'], stdout=out, stderr=subprocess.STDOUT)
        while r.poll() is None:
            print('TIEN_DO', 85*sum(1 for _ in BG.glob('*.jpg'))//n, 'dựng nền 3D', flush=True)
            try: r.wait(60)
            except subprocess.TimeoutExpired: pass
    said = blog.read_text('utf-8', 'replace')
    if 'XONG' not in said: raise SystemExit('Blender lỗi:\n'+said[-3000:])
    print('nền xong', flush=True)
    wav = P.WORK/'mix.wav'; w = wave.open(str(wav), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((soundtrack()*32767).astype(np.int16).tobytes()); w.close()
    part = OUT.with_name(OUT.stem+'.part.mp4')       # chỉ thành video full khi ghép xong
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(wav),
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(part)], stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(frame(f).tobytes())
        if f % 200 == 0: print('TIEN_DO', 85+15*f//n, 'ghép khung', flush=True)
    p.stdin.close()
    if p.wait(): raise SystemExit('ffmpeg lỗi')
    part.replace(OUT)
    print(OUT)

if __name__ == '__main__': main()
