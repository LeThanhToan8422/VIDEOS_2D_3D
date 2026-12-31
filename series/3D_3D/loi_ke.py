"""Phần chung của một tập từ tập 2: mốc giờ theo giọng đọc, bảng số góc trên, chữ to, nhạc và tiếng.
<tập>/build.py chỉ khai dữ liệu rồi gọi tao(...); dung.py đọc LINES, CLIPS, SR, TOTAL, CAPS, overlay, soundtrack.
Chưa có giọng đọc thì ước lượng thời lượng để soát khung trước (chỉ cho lệnh 'xem')."""
import sys, pathlib, wave
import numpy as np
from PIL import ImageDraw, ImageFont

W, H, SR = 1920, 1080, 48000
FONT = 'C:/Windows/Fonts/arialbd.ttf'
WHITE, YELLOW, RED, GREEN, INK = (255, 255, 255), (255, 214, 40), (255, 82, 50), (90, 215, 90), (22, 14, 20)
_fc = {}


def font(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]


def text(d, s, cx, y, sz, color=WHITE, stroke=10, limit=W-120):
    w = d.textlength(s, font=font(sz))
    if w > limit: sz = int(sz*limit/w); w = d.textlength(s, font=font(sz))
    d.text((cx-w/2, y), s, font=font(sz), fill=color, stroke_width=stroke, stroke_fill=INK)


def tien(v):
    """nghìn đồng -> chữ"""
    return f'{v/1000:g} triệu'.replace('.', ',') if v >= 1000 else f'{v:g} nghìn'


def _giong(work, i, cau):
    f = work/'voice'/f's{i:02d}.wav'
    if f.exists():
        with wave.open(str(f)) as w:
            assert w.getframerate() == SR, f
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768, True
    return np.full(int(len(cau)/14.5*SR), .02, np.float32), False


def tao(tap, script, nghi, bang, tu_cau, buoc, lang):
    """tap: 'ep02'; script: [(mã, câu)]; nghi: {mã: giây nghỉ sau câu}; bang: tên bảng số;
    tu_cau: mã câu bảng bắt đầu hiện; buoc: [(mã, vị trí 0..1, số mới)], số đầu tiên là số khi bảng hiện;
    lang: (mã đầu, mã cuối) các đoạn lắng, nhạc thưa và êm. Trả dict để build.py đưa vào globals()."""
    work = pathlib.Path.home()/'tdk_work'/'3D_3D'/tap
    got = [_giong(work, i, s) for i, (_, s) in enumerate(script)]
    CLIPS = [c for c, _ in got]
    if not all(ok for _, ok in got) and sys.argv[2:3] != ['xem']:
        raise SystemExit(f'{tap}: thiếu giọng đọc ở {work/"voice"}; chạy tts.py trước (chỉ lệnh xem chạy được khi chưa có giọng)')
    LINES, t = [], 0.0
    for i, ((shot, s), c) in enumerate(zip(script, CLIPS)):
        lead = .15 if i == 0 else .12
        dur = len(c)/SR; end = t+lead+dur+nghi.get(shot, .22)
        LINES.append(dict(shot=shot, text=s, say=t+lead, dur=dur, **{'from': t, 'to': end})); t = end
    TOTAL = t+.4; LINES[-1]['to'] = TOTAL
    at = {l['shot']: l for l in LINES}
    gio = lambda ma, u: at[ma]['from']+u*(at[ma]['to']-at[ma]['from'])
    doi, cu = [], None
    for ma, u, v in buoc:
        doi.append((gio(ma, u), v if cu is None else cu, v)); cu = v
    hien = at[tu_cau]['from']

    def overlay(img, t):
        d = ImageDraw.Draw(img)
        if t < hien: return img
        v, last = doi[0][2], None
        for moc, a, b in doi:
            if t >= moc and a != b: v, last = b, (moc, a, b)
        hot = last and t-last[0] < 1.0
        col = (GREEN if last[2] > last[1] else RED) if hot else WHITE
        d.rounded_rectangle((44, 40, 470, 190), 28, fill=(32, 24, 40), outline=col, width=9 if hot else 5)
        text(d, bang, 257, 52, 34, (200, 190, 215), 0)
        text(d, tien(v), 257, 96, int(72*(1+(.25*max(0, 1-(t-last[0])/.3) if last else 0))), col, 0, 400)
        if hot:
            diff = last[2]-last[1]; u = t-last[0]
            text(d, ('+' if diff > 0 else '-')+tien(abs(diff)), 1520, int(250-90*u), int(130*(1+.3*max(0, 1-u*4))), col, 14, 760)
        return img

    def soundtrack():
        out = np.zeros(int((TOTAL+1)*SR), np.float32)

        def add(t, x):
            n = max(0, int(t*SR)); x = x[:max(0, len(out)-n)]; out[n:n+len(x)] += x.astype(np.float32)

        def tone(f, d, k, v): tt = np.arange(int(d*SR))/SR; return v*np.sin(2*np.pi*f*tt)*np.exp(-tt*k)
        for l, c in zip(LINES, CLIPS): add(l['say'], c)
        for moc, a, b in doi:                                           # tiếng tiền: thêm thì cao dần, bớt thì trầm dần
            if a != b:
                for j, f in enumerate((880, 1320, 1760) if b > a else (990, 660)): add(moc+j*.08, tone(f, .3, 14, .08))
        chords = ((261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7))
        em = [(at[a]['from'], at[b]['to']) for a, b in lang]
        beat, j, t = .6, 0, 0.0
        while t < TOTAL-.5:
            ch = chords[(j//8) % 4]
            if any(a <= t < b for a, b in em):
                if j % 2 == 0: add(t, tone(ch[(j//2) % 3], 1.1, 3.0, .035))
            else:
                add(t, tone(ch[j % 3]*2, .25, 16, .022))
                if j % 4 == 0: add(t, tone(ch[0]/2, .45, 8, .06))
            j += 1; t += beat/2
        return np.clip(out[:int(TOTAL*SR)], -1, 1)

    return dict(SR=SR, CLIPS=CLIPS, LINES=LINES, TOTAL=TOTAL, CAPS=[], overlay=overlay, soundtrack=soundtrack)
