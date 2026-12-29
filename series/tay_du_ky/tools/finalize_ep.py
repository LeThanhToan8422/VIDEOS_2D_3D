"""Assemble the full episode + vertical Shorts from per-scene mp4s.  finalize_ep.py ep01
Shorts: 1080x1920, each <=175 s (YouTube Shorts limit 180 s), grouped by whole scenes, as few/long as possible (never tiny clips)."""
import sys, pathlib, subprocess, json
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
from epsplit import XD, group_shorts, lead_cut, HOOK_S, hook_words
import thumb_art                                  # câu móc của Short = câu móc trên ảnh bìa
from PIL import Image, ImageDraw, ImageFont
ep =sys.argv[1] if len(sys.argv) > 1 else 'ep01'
OUT = paths.SERIES_DIR/'output'; SH = OUT/'shorts'; SH.mkdir(exist_ok=True)
files = []
for sc in ['scene%02d' % i for i in range(1, 9)]:
    p = OUT/f'{ep}_{sc}.mp4'
    for old in OUT.glob(f'{ep}_{sc}_v*.mp4'):  # versioned render output -> overwrite the plain name
        old.replace(p)
    if p.exists(): files.append((sc, p))
    else: print('MISSING', p)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]).decode().strip())
D = [dur(p) for _, p in files]; print({sc: round(d, 1) for (sc, _), d in zip(files, D)}, 'total', round(sum(D), 1))
TRANS = ['fade', 'wipeleft', 'circleopen', 'slideleft', 'fadewhite', 'zoomin', 'radial', 'wiperight', 'slideup', 'circleclose']
def concat(paths_, out, first=0):
    """noi cac canh bang chuyen canh xfade (+acrossfade tieng). 1 canh -> copy. first: lech bang kieu chuyen de cac Short khac nhau"""
    if len(paths_) == 1:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(paths_[0]), '-c', 'copy', str(out)], check=True); return
    ds = [dur(p) for p in paths_]; inp = []; fc = []; cum = ds[0]; vlab = '0:v'; alab = '0:a'
    for p in paths_: inp += ['-i', str(p)]
    for k in range(1, len(paths_)):
        tr = TRANS[(first+k-1) % len(TRANS)]; off = cum-XD
        fc.append(f'[{vlab}][{k}:v]xfade=transition={tr}:duration={XD}:offset={off:.3f}[v{k}]'); fc.append(f'[{alab}][{k}:a]acrossfade=d={XD}[a{k}]')
        vlab = f'v{k}'; alab = f'a{k}'; cum += ds[k]-XD
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', ';'.join(fc), '-map', f'[{vlab}]', '-map', f'[{alab}]', '-c:v', 'libx264', '-crf', '17',
                    '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', str(out)], check=True)
import coldopen                                   # tập có coldopen.json: mở đầu bằng đoạn hay nhất
cfg = coldopen.config(ep); full = OUT/f'{ep}_FULL.mp4'
if not cfg: concat([p for _, p in files], full)
else:
    body = OUT/f'_{ep}_body.mp4'; concat([p for _, p in files], body)
    coldopen.prepend(dict(files)[cfg['scene']], *coldopen.span(ep, cfg), body, full, cfg['card']); body.unlink()
# group scenes into the fewest Shorts of <=175 s, then balance lengths
k, b = group_shorts(D); print('shorts:', k, [round(sum(D[b[i]:b[i+1]]), 1) for i in range(k)])
vf = "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:6,eq=brightness=-0.12[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[s]"
vf += f";[s][1:v]overlay=enable='lt(t,{HOOK_S})'[v]"
def hook_png(path):
    """chữ móc to ở dải mờ phía trên khung phim, không che mặt nhân vật"""
    n = int(ep[2:]); sp = thumb_art.SPEC.get(n) or thumb_art.auto_spec(n)
    text = hook_words(sp['hook'] if sp else thumb_art.publish.ep_meta(n)[0])
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fs = 130
    while True:
        f = ImageFont.truetype(thumb_art.thumbs.FONT, fs); lines = thumb_art.thumbs.wrap(d, text, f, 980)
        if fs <= 60 or (len(lines) <= 3 and all(d.textlength(ln, font=f) <= 980 for ln in lines)): break
        fs -= 6
    y = 656 - 50 - len(lines) * int(fs * 1.15)      # khung phim 1080x608 bắt đầu ở y=656
    for ln in lines:
        d.text(((1080 - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=(255, 214, 61), stroke_width=fs // 9, stroke_fill=(30, 8, 20)); y += int(fs * 1.15)
    im.save(path)
hook = OUT/f'_{ep}_hook.png'; hook_png(hook)
notes = []
for i in range(k):
    grp = files[b[i]:b[i+1]]; tmp = OUT/f'_g{i}.mp4'; concat([p for _, p in grp], tmp, first=3*i); o = SH/f'{ep}_short_{i+1}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(lead_cut(ep)), '-i', str(tmp), '-i', str(hook), '-filter_complex', vf, '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', str(o)], check=True)
    tmp.unlink(); notes.append(f'{o.name}: scenes {[s for s, _ in grp]}  {dur(o):.1f}s')
hook.unlink()
(SH/'README.txt').write_text('\n'.join(notes)+'\n'); print('\n'.join(notes))
