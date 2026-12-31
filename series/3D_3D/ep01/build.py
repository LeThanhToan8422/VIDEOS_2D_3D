"""Tập 1: mốc giờ theo giọng đọc, dựng hình 3D (film.py), thêm bảng cân, số to, phụ đề, tiếng.
python build.py            dựng cả video        python build.py xem [mã cảnh...]   tờ khung xem thử        python build.py bia"""
import sys, json, math, wave, subprocess, pathlib, shutil
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from lines import SCRIPT, THUMB

W, H, FPS, RFPS, SR = 1920, 1080, 30, 15, 48000          # hình chuyển động 15 khung/giây (nhịp hoạt hình), xuất 30
BLENDER = r'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
WORK = pathlib.Path.home()/'tdk_work'/'3D_3D'/'ep01'
OUT = HERE.parent/'output'/'ep01_FULL.mp4'
FONT = 'C:/Windows/Fonts/arialbd.ttf'
WHITE, YELLOW, RED, GREEN, INK = (255, 255, 255), (255, 214, 40), (255, 82, 50), (90, 215, 90), (22, 14, 20)
BEAT = {'quaylai': .9, 'hieu2': .8, 'fan2': .8, 'meo2': .7, 'phat2': .7, 'hoi': 1.0, 'nghi': .7, 'dep': .9, 'yen2': 1.0, 'cuoi': .6, 'cuoi2': 1.2, 'mic3': 1.0, 'me3': .8, 'me8': .9, 'me9': 1.4, 'me10': .8, 'me11': .8, 'het': 2.2, 'me': .6}
# cân nặng đổi ở cảnh nào: (vị trí trong cảnh 0..1, số mới)
WEIGHT = {'can': (.55, 39), 'rang2': (.4, 38), 'rang3': (.2, 36), 'lop2': (.1, 35), 'thu2': (.7, 34), 'thu4': (.6, 32), 'thu6': (.75, 31),
          'thay2': (.2, 30), 'doi2': (.8, 28), 'tap6': (.35, 25), 'fan2': (.7, 24), 'fan4': (.7, 12), 'meo': (.7, 6), 'ngon2': (.6, 5),
          'bay3': (.12, 4), 'mic4': (.6, 3), 'cot6': (.12, 2), 'yen3': (.45, 2.5), 'nang2': (.8, 3), 'nang3': (.8, 3.5), 'nang5': (.7, 4),
          'nang6': (.7, 4.5), 'dat': (.6, 30)}
BIG = {'quaylai': (.45, '1 THÁNG TRƯỚC', YELLOW), 'hieu': (.35, 'NÓI DỐI = NHẸ ĐI', YELLOW), 'hieu2': (.4, 'NÓI THẬT = 0 kg', WHITE), 'ngon': (.6, '"Ừ, NGON LẮM!"', GREEN),
       'gio3': (.45, 'ĂN ĐÂY HAY MANG VỀ?', YELLOW), 'dep': (.3, '"ĐẸP!"', GREEN), 'yen': (.4, 'CÂN KHÔNG KÊU', YELLOW), 'quyet': (.3, 'CHỈ NÓI THẬT!', YELLOW),
       'gia': (.4, 'CÓ 12.000 / CẦN 5 TRIỆU', YELLOW), 'thu4': (.35, 'QUÁ ĐÁNG = TRỪ GẤP ĐÔI', YELLOW), 'mic2': (.5, 'CÓ GIAN LẬN KHÔNG?', RED),
       'me3': (.35, 'TOÀN LÀ ĐÁ!', RED), 'me6': (.4, 'BAO NHIÊU NĂM RỒI...', WHITE), 'me9': (.7, '"ĐÓI."', YELLOW), 'het': (.6, 'LỢN ĐẤT: 17.000', YELLOW), 'cot4': (.35, '2 TRIỆU LƯỢT XEM', YELLOW)}

def load(i):
    w = wave.open(str(WORK/'voice'/f's{i:02d}.wav')); assert w.getframerate() == SR
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
CLIPS = [load(i) for i in range(len(SCRIPT))]

LINES, t = [], 0.0
for i, ((shot, text_), c) in enumerate(zip(SCRIPT, CLIPS)):
    lead = .15 if i == 0 else .12
    dur = len(c)/SR; end = t+lead+dur+BEAT.get(shot, .22)
    LINES.append(dict(shot=shot, text=text_, say=t+lead, dur=dur, **{'from': t, 'to': end})); t = end
TOTAL = t+.4; LINES[-1]['to'] = TOTAL
NR = int(TOTAL*RFPS)

def loud(t):
    for l, c in zip(LINES, CLIPS):
        if l['say'] <= t < l['say']+l['dur']:
            n = int((t-l['say'])*SR); s = c[max(0, n-1200):n+1200]
            return float(np.sqrt((s**2).mean())) if len(s) else 0.0
    return 0.0

CHANGES, _w = [], 40
for l in LINES:
    if l['shot'] in WEIGHT:
        u, v = WEIGHT[l['shot']]; at = l['from']+u*(l['to']-l['from']); CHANGES.append((at, _w, v)); _w = v
HUD_FROM = next(l['from'] for l in LINES if l['shot'] == 'can')

def chunks():
    out = []
    for l in LINES:
        words = l['text'].split(); groups = []
        while words:
            n = 0
            while n < len(words) and n < 7:
                n += 1
                if words[n-1][-1] in '.:?!,' and n >= 3: break
            if len(words)-n in (1, 2): n = len(words)
            groups.append(' '.join(words[:n])); words = words[n:]
        total = sum(len(g) for g in groups); t = l['say']
        for g in groups:
            d = l['dur']*len(g)/total; out.append((g, t, t+d)); t += d
    return out
CAPS = chunks()

_fc = {}
def font(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]
def text(d, s, cx, y, sz, color=WHITE, stroke=10, limit=W-120):
    w = d.textlength(s, font=font(sz))
    if w > limit: sz = int(sz*limit/w); w = d.textlength(s, font=font(sz))
    d.text((cx-w/2, y), s, font=font(sz), fill=color, stroke_width=stroke, stroke_fill=INK)

def kg(v): return (f'{v:g}').replace('.', ',')

# thẻ đồ hoạ chen giữa phim: mã cảnh -> (từ, đến, kiểu, dữ liệu)
CARDS = {'can': (.52, 1.0, 'dial', (40, 39, 'SÁNG HÔM SAU')), 'rang2': (.35, 1.0, 'dial', (39, 38, '1 CÂU NÓI DỐI')),
         'hieu': (.45, 1.0, 'rule', None), 'meo2': (.35, 1.0, 'vs', (7, 6)), 'haiky': (.05, .5, 'dial', (3, 2, 'CÒN ĐÚNG')),
         'yen': (.0, .4, 'dial', (2, 2, 'NÓI THẬT')), 'hoc3': (.0, .5, 'book', None), 'da': (.45, 1.0, 'bag', None),
         'san2': (.0, .45, 'score', None), 'phat': (.0, .55, 'dishes', None)}

def _bg(color, t):
    im = Image.new('RGB', (W, H), color); d = ImageDraw.Draw(im)
    light = tuple(min(255, v+22) for v in color)
    for k in range(14):
        a = k*math.tau/14+t*.25
        d.polygon([(W/2, H/2), (W/2+1600*math.cos(a), H/2+1600*math.sin(a)), (W/2+1600*math.cos(a+.2), H/2+1600*math.sin(a+.2))], fill=light)
    return im, d

def _dial(d, cx, cy, r, v, top):
    d.rounded_rectangle((cx-r-60, cy-r-60, cx+r+60, cy+r+150), 90, fill=(255, 255, 255), outline=INK, width=16)
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(255, 246, 224), outline=INK, width=12)
    ang = lambda x: math.radians(150+240*x/top)
    for i in range(int(top)+1):
        a = ang(i); big = i % 5 == 0 or top < 10
        d.line((cx+math.cos(a)*r*(.8 if big else .87), cy+math.sin(a)*r*(.8 if big else .87), cx+math.cos(a)*r*.94, cy+math.sin(a)*r*.94), fill=INK, width=10 if big else 4)
        if big: text(d, str(i), cx+math.cos(a)*r*.65, cy+math.sin(a)*r*.65-28, 48, INK, 0)
    a = ang(v); px, py = math.cos(a+math.pi/2)*20, math.sin(a+math.pi/2)*20
    d.polygon([(cx+px, cy+py), (cx-px, cy-py), (cx+math.cos(a)*r*.86, cy+math.sin(a)*r*.86)], fill=RED, outline=INK)
    d.ellipse((cx-34, cy-34, cx+34, cy+34), fill=INK)

def card(t):
    for l in LINES:
        if l['shot'] not in CARDS or not l['from'] <= t < l['to']: continue
        a, b, kind, data = CARDS[l['shot']]; u = (t-l['from'])/(l['to']-l['from'])
        if not a <= u < b: return None
        k = min(1.0, (u-a)/max(.01, (b-a)*.45)); k = k*k*(3-2*k)
        if kind == 'dial':
            old, new, title = data
            same = old == new
            im, d = _bg((46, 150, 120) if same else (236, 122, 60), t)
            v = old+(new-old)*k + (.0 if same else math.sin(t*22)*.35*(1-k))
            _dial(d, W/2, 455, 265, v, 40 if old > 10 else 6)
            text(d, title, W/2, 40, 104, YELLOW, 14)
            text(d, f'{kg(round(v*2)/2)} kg', W/2, 735, 120, GREEN if same else RED, 12)
        elif kind == 'rule':
            im, d = _bg((112, 80, 190), t)
            text(d, 'LUẬT MỚI', W/2, 90, 110, WHITE, 14)
            for y, left, right, col, at in ((300, 'NÓI DỐI', '-1 kg', RED, .0), (600, 'NÓI THẬT', '0 kg', GREEN, .5)):
                if k >= at:
                    d.rounded_rectangle((250, y, 1670, y+220), 60, fill=(255, 255, 255), outline=INK, width=14)
                    text(d, left, 700, y+48, 110, INK, 0); text(d, '=', 1130, y+48, 110, INK, 0); text(d, right, 1420, y+38, 130, col, 10)
        elif kind == 'book':
            im, d = _bg((214, 80, 96), t)
            d.rounded_rectangle((610, 200, 1310, 900), 30, fill=(74, 111, 208), outline=INK, width=16)
            d.rectangle((610, 200, 700, 900), fill=(48, 76, 160), outline=INK, width=12)
            d.rectangle((790, 300, 1210, 480), fill=(255, 250, 236), outline=INK, width=10); text(d, 'BÀI TẬP', 1000, 340, 90, INK, 0)
            text(d, 'CHƯA MỞ', W/2, 60, int(130*(1+.3*max(0, 1-k*5))), YELLOW, 16)
            for x_, y_ in ((760, 620), (900, 760), (1100, 650), (1180, 800)): d.ellipse((x_, y_, x_+22, y_+22), fill=(190, 205, 240))
        elif kind == 'bag':
            im, d = _bg((70, 160, 190), t)
            d.arc((820, 130, 1100, 420), 180, 360, fill=INK, width=36)
            d.rounded_rectangle((640, 280, 1280, 920), 140, fill=(74, 111, 208), outline=INK, width=16)
            for i, (x_, y_, r) in enumerate(((820, 720, 130), (1050, 740, 140), (940, 560, 120), (1130, 520, 90), (780, 520, 85))):
                if k*6 > i: d.ellipse((x_-r, y_-r*.8, x_+r, y_+r*.8), fill=(150, 146, 162), outline=INK, width=12)
            text(d, 'CẶP = ĐÁ', W/2, 30, 120, YELLOW, 16)
        elif kind == 'score':
            im, d = _bg((52, 72, 130), t)
            d.rounded_rectangle((300, 240, 1620, 820), 60, fill=(26, 22, 34), outline=(255, 255, 255), width=14)
            text(d, 'ĐỘI BẠN', 640, 290, 90, YELLOW, 0); text(d, 'ĐỐI THỦ', 1280, 290, 90, (170, 170, 190), 0)
            text(d, str(int(round(10*k))), 640, 450, 280, GREEN, 0); text(d, '0', 1280, 450, 280, RED, 0); text(d, ':', 960, 440, 260, WHITE, 0)
            text(d, '10 TRẬN THẮNG LIỀN', W/2, 70, 100, WHITE, 14)
        elif kind == 'dishes':
            im, d = _bg((96, 170, 110), t)
            for i in range(11):
                if k*13 > i:
                    y_ = 880-i*55; x_ = W/2+math.sin(i*1.9)*40
                    d.ellipse((x_-330, y_-55, x_+330, y_+45), fill=(255, 250, 240), outline=INK, width=11)
                    d.ellipse((x_-190, y_-40, x_+190, y_+5), outline=(120, 170, 220), width=9)
            text(d, 'RỬA BÁT: 3 NGÀY', W/2, 40, 116, YELLOW, 16)
        else:
            cat_kg, you = data
            im, d = _bg((74, 130, 214), t)
            text(d, 'AI NẶNG HƠN?', W/2, 60, 110, YELLOW, 14)
            tip = .16*k; cx, cy = W/2, 640
            ends = [(cx-560*math.cos(tip), cy+560*math.sin(tip)), (cx+560*math.cos(tip), cy-560*math.sin(tip))]
            d.polygon([(cx-90, 900), (cx+90, 900), (cx, cy)], fill=(255, 196, 60), outline=INK)
            d.line(ends, fill=INK, width=38)
            for (ex, ey), name, w_, col in zip(ends, ('CON MÈO', 'BẠN'), (cat_kg, you), ((242, 160, 61), (255, 154, 31))):
                d.rounded_rectangle((ex-230, ey-300, ex+230, ey-20), 70, fill=(255, 255, 255), outline=INK, width=14)
                text(d, name, ex, ey-270, 76, col, 8); text(d, f'{w_} kg', ex, ey-170, 120, INK, 0)
        return im
    return None

def overlay(img, t):
    c = card(t)
    if c is not None: img = c
    d = ImageDraw.Draw(img)
    if t >= HUD_FROM and c is None:                                         # bảng cân nặng góc trên trái
        v, last = 40, None
        for at, a, b in CHANGES:
            if t >= at: v, last = b, (at, a, b)
        hot = last and t-last[0] < .8
        col = (RED if last[2] < last[1] else GREEN) if hot else WHITE
        d.rounded_rectangle((44, 40, 430, 190), 28, fill=(32, 24, 40), outline=col, width=9 if hot else 5)
        text(d, 'CÂN NẶNG', 237, 52, 34, (200, 190, 215), 0)
        text(d, f'{kg(v)} kg', 237, 92, int(78*(1+(.25*max(0, 1-(t-last[0])/.3) if last else 0))), col, 0)
        if hot:
            diff = last[2]-last[1]; u = (t-last[0])/.8
            text(d, f'{"+" if diff > 0 else "-"}{kg(abs(diff))} kg', 1560, int(250-90*u), int(150*(1+.3*max(0, 1-u*4))), col, 14, 700)
    for l in LINES:
        if c is None and l['from'] <= t < l['to'] and l['shot'] in BIG:
            u, s, col = BIG[l['shot']]; at = l['from']+u*(l['to']-l['from'])
            if t >= at: text(d, s, W/2+(180 if t >= HUD_FROM else 0), 60, int(104*(1+.3*max(0, 1-(t-at)/.18))), col, 14, W-560)
    for s, a, b in CAPS:
        if a <= t < b: text(d, s, W/2, 935, 76, WHITE, 13); break
    return img

def soundtrack():
    out = np.zeros(int((TOTAL+1)*SR), np.float32); rng = np.random.default_rng(3)
    def add(t, x):
        n = max(0, int(t*SR)); x = x[:max(0, len(out)-n)]; out[n:n+len(x)] += x.astype(np.float32)
    def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
    def tone(f, d, k, v): tt, e = env(d, k); return v*np.sin(2*np.pi*f*tt)*e
    for l, c in zip(LINES, CLIPS): add(l['say'], c)
    for at, a, b in CHANGES:                                                # tiếng cân: xuống trầm dần, lên cao dần
        for j, f in enumerate((1320, 990) if b < a else (880, 1320)): add(at+j*.09, tone(f, .3, 14, .09))
    for l in LINES:
        if l['shot'] in ('nhay', 'san', 'ro', 'lop2', 'quat', 'gio2', 'nang4'):
            tt = np.arange(int(.6*SR))/SR; add(l['from']+.3*(l['to']-l['from']), .06*np.sin(2*np.pi*(280*tt+520*tt*tt))*np.sin(np.pi*tt/.6))
        if l['shot'] in ('da', 'da2', 'dat', 'phat'): add(l['from']+.55*(l['to']-l['from']), tone(70, .25, 20, .4))
        if l['shot'] in BIG: add(l['from']+BIG[l['shot']][0]*(l['to']-l['from']), tone(520, .25, 16, .08))
    beat = 60/100
    chords = ((261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7))
    tender = next(l['from'] for l in LINES if l['shot'] == 'tranh'); back = next(l['from'] for l in LINES if l['shot'] == 'nang'); mom = next(l['from'] for l in LINES if l['shot'] == 'me')
    j = 0; t = 0.0
    while t < TOTAL-.5:
        ch = chords[(j//8) % 4]
        if tender <= t < back or t >= mom:
            if j % 2 == 0: add(t, tone(ch[(j//2) % 3], 1.1, 3.0, .035))        # đoạn lắng: thưa, êm
        else:
            add(t, tone(ch[j % 3]*2, .25, 16, .022))
            if j % 4 == 0: add(t, tone(ch[0]/2, .45, 8, .06))
        j += 1; t += beat/2
    return np.clip(out[:int(TOTAL*SR)], -1, 1)

def timeline():
    p = WORK/'timeline.json'; WORK.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(dict(fps=RFPS, frames=NR, lines=[{k: l[k] for k in ('shot', 'from', 'to')} for l in LINES], loud=[round(loud(n/RFPS), 4) for n in range(NR)])), 'utf-8')
    return p

def blender(out, pct, frames=None):
    return [BLENDER, '-b', '-P', str(HERE/'film.py'), '--', str(timeline()), str(out), str(pct)]+([','.join(map(str, frames))] if frames else [])

def render_some(marks, pct, folder):
    test = WORK/folder; shutil.rmtree(test, ignore_errors=True)
    r = subprocess.run(blender(test, pct, marks), capture_output=True, text=True, encoding='utf-8', errors='replace')
    if 'XONG' not in r.stdout: raise SystemExit('Blender lỗi:\n'+r.stdout[-3000:]+r.stderr[-3000:])
    return test

def main():
    args = sys.argv[1:]
    if args[:1] == ['xem']:
        want = args[1:] or [l['shot'] for l in LINES]
        pos = .7
        marks = [int((l['from']+pos*(l['to']-l['from']))*RFPS) for l in LINES if l['shot'] in want]
        test = render_some(marks, 25, 'xem')
        cells = [overlay(Image.open(test/f'{n:05d}.jpg').convert('RGB').resize((W, H)), n/RFPS).resize((384, 216), Image.LANCZOS) for n in marks]
        cols = 5; sheet = Image.new('RGB', (cols*384, (len(cells)+cols-1)//cols*216))
        for j, c in enumerate(cells): sheet.paste(c, ((j % cols)*384, (j//cols)*216))
        sheet.save(WORK/'xem.jpg', quality=92); print(WORK/'xem.jpg', 'dài', round(TOTAL, 1), 's'); return
    if args[:1] == ['bia']:
        l = next(l for l in LINES if l['shot'] == 'den'); n = int((l['from']+.75*(l['to']-l['from']))*RFPS)
        test = render_some([n], 100, 'bia')
        img = Image.open(test/f'{n:05d}.jpg').convert('RGB'); d = ImageDraw.Draw(img)
        text(d, THUMB[0], 480, 90, 210, WHITE, 26, 880); text(d, THUMB[1], 480, 340, 210, YELLOW, 26, 880)
        OUT.parent.mkdir(exist_ok=True); img.save(OUT.with_name('ep01_bia.jpg'), quality=93); print(OUT.with_name('ep01_bia.jpg')); return
    print('dài', round(TOTAL, 1), 'giây,', NR, 'khung hình 3D')
    bg = WORK/'bg'; blog = WORK/'blender.log'
    with open(blog, 'w', encoding='utf-8', errors='replace') as out:
        r = subprocess.Popen(blender(bg, 100), stdout=out, stderr=subprocess.STDOUT)
        while r.poll() is None:
            print('TIEN_DO', 85*sum(1 for _ in bg.glob('*.jpg'))//NR, 'dựng hình 3D', flush=True)
            try: r.wait(60)
            except subprocess.TimeoutExpired: pass
    said = blog.read_text('utf-8', 'replace')
    if 'XONG' not in said: raise SystemExit('Blender lỗi:\n'+said[-3000:])
    wav = WORK/'mix.wav'; w = wave.open(str(wav), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((soundtrack()*32767).astype(np.int16).tobytes()); w.close()
    OUT.parent.mkdir(exist_ok=True); part = OUT.with_name(OUT.stem+'.part.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(wav),
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(part)], stdin=subprocess.PIPE)
    src, base = None, None
    for n in range(int(TOTAL*FPS)):
        k = min(NR-1, n*RFPS//FPS)
        if k != src: src, base = k, Image.open(bg/f'{k:05d}.jpg').convert('RGB')
        p.stdin.write(overlay(base.copy(), n/FPS).tobytes())
        if n % 300 == 0: print('TIEN_DO', 85+15*n//int(TOTAL*FPS), 'ghép khung', flush=True)
    p.stdin.close()
    if p.wait(): raise SystemExit('ffmpeg lỗi')
    part.replace(OUT); print(OUT)

if __name__ == '__main__': main()
