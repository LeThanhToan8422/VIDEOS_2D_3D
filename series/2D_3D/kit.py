"""Phần ghép khung dùng chung của series: nhân vật 2D lên nền 3D, chỉnh màu, phụ đề, tiếng, dựng video.
Mỗi tập đưa vào plan (mốc giờ, máy quay, diễn viên) và một Episode (hiệu ứng, chữ, tiếng riêng)."""
import sys, math, wave, random, subprocess, pathlib, shutil
import numpy as np, cairo, cv2
from PIL import Image, ImageDraw, ImageFont
import chars

SR = 48000                                        # VieNeu ghi 48 kHz
BLENDER = r'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
FONT = 'C:/Windows/Fonts/arialbd.ttf'
YELLOW, WHITE, RED = (255, 214, 40), (255, 255, 255), (255, 82, 50)
cv2.setNumThreads(2)

_fc = {}
def font(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]

def text(img, s, y, sz, color=WHITE, stroke=12, cx=None):
    d = ImageDraw.Draw(img); W = img.width
    w = d.textlength(s, font=font(sz))
    if w > W-90: sz = int(sz*(W-90)/w); w = d.textlength(s, font=font(sz))
    d.text(((cx or W/2)-w/2, y), s, font=font(sz), fill=color, stroke_width=stroke, stroke_fill=(18, 10, 6))

def mark(cr, s, x, y, sz, fill='#ffd23f'):
    """chữ hiệu ứng viền đậm, giữa tại (x, y)"""
    cr.select_font_face('Arial', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(sz)
    cr.new_path(); cr.move_to(x-cr.text_extents(s).x_advance/2, y); cr.text_path(s)
    chars.col(cr, chars.INK); cr.set_line_width(sz*.2); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve(); chars.col(cr, fill); cr.fill()

def burst(cr, x, y, r, fill='#ffe14a', n=12, a=1.0):
    for i in range(n*2):
        an = i*math.pi/n; rr = r if i % 2 == 0 else r*.45
        (cr.move_to if i == 0 else cr.line_to)(x+rr*math.cos(an), y+rr*math.sin(an))
    cr.close_path(); chars.col(cr, fill, a); cr.fill_preserve(); chars.col(cr, chars.INK, a); cr.set_line_width(7); cr.stroke()

def arrow(cr, a, b, fill='#ffd23f', w=14, both=True):
    """mũi tên viền đậm từ a tới b (toạ độ màn hình)"""
    an = math.atan2(b[1]-a[1], b[0]-a[0]); h = w*3
    for lw, c in ((w+12, chars.INK), (w, fill)):
        cr.new_path(); cr.move_to(*a); cr.line_to(*b)
        for p, d in ((b, an), (a, an+math.pi)) if both else ((b, an),):
            cr.move_to(p[0]-h*math.cos(d-.6), p[1]-h*math.sin(d-.6)); cr.line_to(*p); cr.line_to(p[0]-h*math.cos(d+.6), p[1]-h*math.sin(d+.6))
        chars.col(cr, c); cr.set_line_width(lw); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()


class Episode:
    """build.py của tập kế thừa lớp này"""
    thumb = ('', '')
    thumb_at = .5
    ask = None                                 # hai dòng câu hỏi ở phần kết (plan.OUTRO = True)

    def __init__(self, here, plan, lines, show=None):
        self.here, self.P, self.lines = here, plan, lines
        P = plan
        self.BG = P.WORK/'bg'
        ep = here.name
        self.out = here.parent/'output'/f'{ep}_FULL.mp4'
        self.clips = [self._load(i) for i in range(P.N)]
        self.caps = [c for i in range(P.N) for c in self._words(i, (show or {}).get(i, lines[i]))]
        self.vig = None

    # ---- tập viết đè
    def fx(self, cr, t, pr): pass                 # hiệu ứng vẽ trên nhân vật
    def titles(self, img, t): pass                # chữ to
    def sounds(self, add, rng): pass              # tiếng động riêng
    def tint(self, t): return (1.0, 1.0, 1.0)     # (B, G, R)

    def _load(self, i):
        w = wave.open(str(self.P.WORK/'voice'/f's{i:02d}.wav')); assert w.getframerate() == SR
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768

    def _words(self, i, line):
        """phụ đề 1-2 từ, chia thời gian theo số ký tự (dấu câu được nghỉ thêm)"""
        P = self.P; w = line.split(); groups = []
        while w:
            n = 1 if w[0][-1] in '.,:!?' or len(w) == 1 else 2
            groups.append(' '.join(w[:n])); w = w[n:]
        cost = [len(g)+(5 if g[-1] in '.,:!?' else 0) for g in groups]; total = sum(cost); t = P.START[i]; out = []
        for g, c in zip(groups, cost):
            d = P.DUR[i]*c/total; out.append((g.strip('.,:'), t, t+d)); t += d
        return out

    def mouth_of(self, t):
        P = self.P
        for i in range(P.N):
            if P.START[i] <= t < P.START[i]+P.DUR[i]:
                n = int((t-P.START[i])*SR); s = self.clips[i][max(0, n-1000):n+1000]
                v = float(np.sqrt((s**2).mean())) if len(s) else 0.0
                return 'open' if v > .09 else ('half' if v > .035 else 'flat')
        return 'flat'

    def actors_layer(self, cr, t, eye, tgt, fov):
        P = self.P; W, H = P.W, P.H; seen = []
        for a in P.actors(t):
            p = P.project(a['pos'], eye, tgt, fov)
            if p and p[2] > 1.0: seen.append((p, a))
        bb, gg, rr = self.tint(t)
        for (x, y, z, ppm), a in sorted(seen, key=lambda s: -s[0][2]):
            k = a['h']*ppm/100.0
            if y-135*k > H or y < -40 or x+75*k < 0 or x-75*k > W: continue
            if a['act'] != 'climb' and not a.get('air'):
                cr.save(); cr.translate(x, y); cr.scale(k, k*.22); cr.new_path(); cr.arc(0, 0, 26, 0, 2*math.pi); cr.set_source_rgba(.08, .02, .05, .55); cr.fill(); cr.restore()
            cr.save(); cr.translate(x, y); cr.translate(0, -50*k); cr.rotate(a['lean']); cr.translate(0, 50*k); cr.scale(k*(-1 if a['flip'] else 1), k)
            cr.push_group()
            chars.draw(cr, a['who'], t, a['act'], a['expr'], a['phase'], a['mouth'] or (self.mouth_of(t) if a['talk'] else 'flat'), a['turn'] or 0.0,
                       nohat=bool(a.get('lump')), lump=a.get('lump') or 0.0)        # có cục u thì mũ văng mất
            body = cr.pop_group()
            if a['act'] != 'climb' and not a.get('air'):                              # bóng đổ xiên theo nắng
                cr.save(); cr.identity_matrix(); cr.translate(x, y)
                cr.transform(cairo.Matrix(1, 0, -.75, -.24, 0, 0)); cr.translate(-x, -y)
                sh = cairo.SurfacePattern(body.get_surface()); m = body.get_matrix(); sh.set_matrix(m)
                cr.set_source_rgba(.07, .02, .14, .3); cr.mask(sh); cr.restore()
            cr.save(); cr.translate(3.2, 2.0); cr.set_source_rgba(.12, .02, .2, .34); cr.mask(body); cr.restore()
            cr.set_source(body); cr.paint()
            g = cairo.LinearGradient(0, 4, 0, -62); g.add_color_stop_rgba(0, .22, .05, .1, .5); g.add_color_stop_rgba(1, .22, .05, .1, 0)
            cr.save(); cr.set_source(g); cr.mask(body); cr.restore()                   # tối dần về chân
            cr.save(); cr.set_source_rgba(min(1, rr*.9), gg*.55, bb*.45, .1); cr.mask(body); cr.restore()
            cr.save(); cr.push_group()                                                 # viền nắng mép trên-trái
            cr.set_source_rgba(1, .9, .6, .85); cr.mask(body)
            cr.set_operator(cairo.OPERATOR_DEST_OUT); cr.translate(.6, .6); cr.set_source_rgba(0, 0, 0, 1); cr.mask(body)
            cr.pop_group_to_source(); cr.paint_with_alpha(.45); cr.restore()
            cr.restore()

    def grade(self, bg, tint):
        W, H = self.P.W, self.P.H
        small = cv2.resize(bg, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32)
        glow = cv2.resize(cv2.GaussianBlur(np.clip(small-205, 0, None)*2.0, (0, 0), 9), (W, H), interpolation=cv2.INTER_LINEAR)
        x = bg.astype(np.float32)/255
        x = x+.34*(x*x*(3-2*x)-x)
        return np.clip((x*255+glow*.5)*np.float32(tint), 0, 255).astype(np.uint8)

    def motion_blur(self, rgb, t):
        P = self.P; W, H = P.W, P.H
        if getattr(P, 'CUTS', False): return rgb          # tập cắt thẳng: không có cú bay để làm nhoè
        i, _ = P.seg(t); u = (t-P.SEG[i])/P.FLY
        if i == 0 or not 0 <= u < 1: return rgb
        a = P.camera(max(0, t-.5/P.FPS)); b = P.camera(t+.5/P.FPS); look = P.camera(t)[1]
        s0 = P.project(look, *a); s1 = P.project(look, *b)
        dx, dy = (s1[0]-s0[0], s1[1]-s0[1]) if s0 and s1 else (0, 0)
        strength = math.sin(math.pi*u)*min(1.0, math.dist(a[0], b[0])/1.2)
        if strength < .15: return rgb
        out = rgb.astype(np.float32); n = 14
        for j in range(1, n):
            z = 1+.05*strength*j/n
            sx, sy = max(-70, min(70, dx*.7)), max(-70, min(70, dy*.7))
            M = np.float32([[z, 0, (1-z)*W/2+sx*j/n], [0, z, (1-z)*H/2+sy*j/n]])
            out += cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return (out/n).astype(np.uint8)

    def frame(self, f, bgdir=None, chu=True):
        P = self.P; W, H = P.W, P.H; t = f/P.FPS
        bg = cv2.imread(str((bgdir or self.BG)/f'{f:05d}.jpg'))
        if bg is None: raise SystemExit(f'thiếu nền khung {f}')
        if bg.shape[1] != W: bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC)
        if self.vig is None:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            self.vig = (1-.2*np.clip((((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.68))**2)-.25, 0, 1))[..., None]
        buf = np.dstack([self.grade(bg, self.tint(t)), np.full((H, W), 255, np.uint8)]).copy()
        surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, W, H)
        cr = cairo.Context(surf)
        eye, tgt, fov = P.camera(t)
        self.actors_layer(cr, t, eye, tgt, fov)
        self.fx(cr, t, lambda p: P.project(p, eye, tgt, fov)); surf.flush()
        rgb = self.motion_blur(np.ascontiguousarray(buf[..., 2::-1]), t)
        img = Image.fromarray((rgb.astype(np.float32)*self.vig).astype(np.uint8))
        if chu:
            for s, a, b in self.caps:
                if a <= t < b:
                    pop = 1.0+.14*max(0.0, 1-(t-a)/.1)
                    text(img, s, 1475-int(48*pop), int(96*pop)); break
            self.titles(img, t)
            if self.ask and t >= P.START[P.N-1]:                        # phần kết: câu hỏi cho người xem
                pop = 1+.25*max(0.0, 1-(t-P.START[P.N-1])/.15)
                text(img, self.ask[0], 230, int(150*pop), WHITE, 20); text(img, self.ask[1], 400, int(150*pop), YELLOW, 20)
        return img

    def soundtrack(self):
        P = self.P; out = np.zeros(int((P.TOTAL+1)*SR), np.float32); rng = np.random.default_rng(3)
        def add(t, x):
            n = max(0, int(t*SR)); x = x[:max(0, len(out)-n)]; out[n:n+len(x)] += x.astype(np.float32)
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        for c, s in zip(self.clips, P.START): add(s, c)
        for i in range(1, P.N):                                   # tiếng vút khi máy bay chuyển đoạn
            tt = np.arange(int(P.FLY*SR))/SR; e = np.sin(np.pi*tt/P.FLY)**2
            add(P.SEG[i], .5*np.convolve(rng.standard_normal(len(tt)), np.ones(24)/24, mode='same')*e)
        beat = 60/112; notes = (220.0, 261.6, 329.6, 293.7, 220.0, 329.6, 392.0, 329.6)     # nhạc nền gảy nhẹ
        outro = getattr(P, 'OUTRO', False)
        stop = P.START[-1]+P.DUR[-1]+.15 if outro else P.TOTAL
        for j in range(int(stop/(beat/2))):
            tt, e = env(.28, 14); f = notes[j % 8]
            add(j*beat/2, .035*(np.sin(2*np.pi*f*tt)+.4*np.sin(4*np.pi*f*tt))*e)
            if j % 4 == 0: tt2, e2 = env(.4, 9); add(j*beat/2, .06*np.sin(2*np.pi*f/2*tt2)*e2)
        self.sounds(add, rng)
        if outro:                                                  # hợp âm kết rồi nhỏ dần
            tt, e = env(1.3, 2.4)
            for f in (220.0, 277.2, 329.6, 440.0): add(stop, .05*np.sin(2*np.pi*f*tt)*e)
            n, m = int(P.TOTAL*SR), int(.6*SR); out[n-m:n] *= np.linspace(1, 0, m)
        out = out[:int(P.TOTAL*SR)]; a = np.abs(out)               # nén mềm phần vượt 0,8 để tiếng động to không bị cắt đỉnh
        return np.where(a > .8, np.sign(out)*(.8+.19*np.tanh((a-.8)/.19)), out)

    def _blender(self, *args, **kw):
        return [BLENDER, '-b', '-P', str(self.here/'scene3d.py'), '--', *map(str, args)]

    def run(self, args):
        """không tham số: dựng cả video; `xem 1.5 7 ...`: tờ khung xem thử; `bia`: ảnh bìa"""
        P = self.P; W = P.W; H = P.H; FPS = P.FPS
        self.out.parent.mkdir(exist_ok=True)
        if args and args[0] == 'bia':
            f = int((float(args[1]) if len(args) > 1 else self.thumb_at)*FPS); test = P.WORK/'bia'; shutil.rmtree(test, ignore_errors=True)
            subprocess.run(self._blender(test, 100, f), check=True, stdout=subprocess.DEVNULL)
            img = self.frame(f, test, chu=False)
            text(img, self.thumb[0], 80, 200, WHITE, 26); text(img, self.thumb[1], 300, 200, YELLOW, 26)
            out = self.out.with_name(f'{self.here.name}_bia.jpg'); img.save(out, quality=93); print(out); return
        if args and args[0] == 'xem':
            marks = [int(float(a)*FPS) for a in args[1:]]; test = P.WORK/'xem'
            shutil.rmtree(test, ignore_errors=True)
            r = subprocess.run(self._blender(test, 50, ','.join(map(str, marks))), capture_output=True, text=True, encoding='utf-8', errors='replace')
            if 'XONG' not in r.stdout: raise SystemExit('Blender lỗi:\n'+r.stdout[-3000:]+r.stderr[-2000:])
            cells = [self.frame(f, test).resize((270, 480), Image.LANCZOS) for f in marks]
            cols = 7; sheet = Image.new('RGB', (cols*270, (len(cells)+cols-1)//cols*480))
            for j, c in enumerate(cells): sheet.paste(c, ((j % cols)*270, (j//cols)*480))
            sheet.save(P.WORK/'xem.jpg', quality=92); print(P.WORK/'xem.jpg'); return
        n = int(P.TOTAL*FPS)
        print('dài', round(P.TOTAL, 1), 'giây,', n, 'khung')
        blog = P.WORK/'blender.log'
        with open(blog, 'w', encoding='utf-8', errors='replace') as out:
            r = subprocess.Popen(self._blender(self.BG, 100), stdout=out, stderr=subprocess.STDOUT)
            while r.poll() is None:
                print('TIEN_DO', 85*sum(1 for _ in self.BG.glob('*.jpg'))//n, 'dựng nền 3D', flush=True)
                try: r.wait(60)
                except subprocess.TimeoutExpired: pass
        said = blog.read_text('utf-8', 'replace')
        if 'XONG' not in said: raise SystemExit('Blender lỗi:\n'+said[-3000:])
        wav = P.WORK/'mix.wav'; w = wave.open(str(wav), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((self.soundtrack()*32767).astype(np.int16).tobytes()); w.close()
        part = self.out.with_name(self.out.stem+'.part.mp4')       # chỉ thành video full khi ghép xong
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(wav),
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000',
                              '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(part)], stdin=subprocess.PIPE)
        for f in range(n):
            p.stdin.write(self.frame(f).tobytes())
            if f % 200 == 0: print('TIEN_DO', 85+15*f//n, 'ghép khung', flush=True)
        p.stdin.close()
        if p.wait(): raise SystemExit('ffmpeg lỗi')
        part.replace(self.out)
        print(self.out)
