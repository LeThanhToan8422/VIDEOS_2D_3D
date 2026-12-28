"""Render a whole What If episode, then FULL + vertical Shorts.   python run.py ep01 [--force]
Resumable: a scene whose mp4 is newer than the script / build.py / backgrounds is skipped. Scene files live in WORK (outside the repo)."""
import os, sys, pathlib, subprocess, shutil, itertools, time
os.environ['TDK_SERIES'] = 'what_if'
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]/'engine')); sys.path.insert(0, str(HERE))
import paths, wi
from PIL import Image, ImageDraw, ImageFont

ep = sys.argv[1]; FORCE = '--force' in sys.argv
TITLE, SCENES = wi.parse(ep)
MP4 = paths.work(ep, 'mp4'); OUT = paths.OUTPUT; SH = OUT/'shorts'; SH.mkdir(parents=True, exist_ok=True)
BGS = {s['bg'] for s in SCENES} | {x[2][0] for s in SCENES for x in s['seq'] if x[0] == 'do' and x[1] == 'bg'}
NEWEST = max(p.stat().st_mtime for p in [wi.SERIES/'scripts'/f'{ep}.ep', wi.SERIES/'characters.py', *[paths.BG_DIR/f'{n}.png' for n in BGS]])


def log(m): print(time.strftime('%H:%M:%S'), m, flush=True)
def ff(*a): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *map(str, a)], check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]).decode().strip())


def scene(i):
    mp4 = MP4/f's{i:02d}.mp4'
    if mp4.exists() and not FORCE and mp4.stat().st_mtime > NEWEST: log(f's{i:02d} up to date'); return mp4
    env = dict(os.environ, WI_EP=ep, WI_SC=str(i)); B = str(HERE/'build.py')
    def py(*a): return subprocess.run([sys.executable, '-X', 'utf8', B, *a], env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    r = py('audio')
    if r.returncode: sys.exit(f's{i:02d} audio failed:\n{r.stderr[-2000:]}')
    N = int(py('info').stdout.split()[1])
    fr = paths.work(ep, f's{i:02d}', 'frames'); shutil.rmtree(fr, ignore_errors=True); fr.mkdir(parents=True, exist_ok=True)
    r = py('0', str(N+5))
    have = len(list(fr.glob('*.png')))
    if have < N: sys.exit(f's{i:02d} render failed {have}/{N}:\n{r.stderr[-2000:]}')
    tmp = MP4/f'_s{i:02d}.mp4'
    ff('-framerate', 24, '-i', fr/'%05d.png', '-i', wi.scene_dir(ep, i)/'audio'/'mix.wav', '-c:v', 'libx264', '-crf', 17, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', tmp)
    tmp.replace(mp4); shutil.rmtree(fr, ignore_errors=True); log(f's{i:02d} done {dur(mp4):.1f}s'); return mp4


TRANS = ['fade', 'wipeleft', 'circleopen', 'slideleft', 'fadewhite', 'zoomin', 'radial', 'wiperight', 'slideup', 'circleclose']
XD = .4


def concat(files, out, first=0):
    if len(files) == 1: ff('-i', files[0], '-c', 'copy', out); return
    ds = [dur(p) for p in files]; inp = []; fc = []; cum = ds[0]; v, a = '0:v', '0:a'
    for p in files: inp += ['-i', p]
    for k in range(1, len(files)):
        fc += [f'[{v}][{k}:v]xfade=transition={TRANS[(first+k-1) % len(TRANS)]}:duration={XD}:offset={cum-XD:.3f}[v{k}]', f'[{a}][{k}:a]acrossfade=d={XD}[a{k}]']
        v, a = f'v{k}', f'a{k}'; cum += ds[k]-XD
    ff(*inp, '-filter_complex', ';'.join(fc), '-map', f'[{v}]', '-map', f'[{a}]', '-c:v', 'libx264', '-crf', 21, '-maxrate', '8M', '-bufsize', '16M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out)


def banner(k, n):
    """transparent 1080x1920 overlay: title above the picture, part number below"""
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im); F = 'C:/Windows/Fonts/verdanab.ttf'
    big = ImageFont.truetype(F, 66); rows, row = [], ''
    for w in TITLE.split():
        if d.textlength((row+' '+w).strip(), font=big) > 1000: rows.append(row); row = w
        else: row = (row+' '+w).strip()
    rows.append(row)
    y = 480-len(rows)*90
    for i, r in enumerate(rows): d.text((540, y+i*90), r, font=big, anchor='ma', fill=(255, 222, 90) if i % 2 else (255, 255, 255), stroke_width=8, stroke_fill=(25, 8, 30))
    d.text((540, 1420), f'PHẦN {k}/{n}', font=ImageFont.truetype(F, 74), anchor='ma', fill=(255, 140, 180), stroke_width=9, stroke_fill=(25, 8, 30))
    d.text((540, 1540), 'Theo dõi để xem tiếp!' if k < n else 'Bạn sẽ chọn gì? Bình luận nha!', font=ImageFont.truetype(F, 42), anchor='ma', fill=(255, 255, 255), stroke_width=6, stroke_fill=(25, 8, 30))
    p = MP4/f'banner{k}.png'; im.save(p); return p


files = [scene(i) for i in range(len(SCENES))]
D = [dur(p) for p in files]
log(f'total {sum(D):.1f}s -> FULL'); full = OUT/f'{ep}_FULL.mp4'; concat(files, full); log(f'FULL {dur(full):.1f}s')
# fewest Shorts of <=175 s on scene boundaries, lengths balanced
n, best = len(D), None
for k in range(1, n+1):
    for cuts in itertools.combinations(range(1, n), k-1):
        b = (0,)+cuts+(n,); L = [sum(D[b[i]:b[i+1]]) for i in range(k)]
        if max(L) <= 175 and (best is None or max(L)-min(L) < best[0]): best = (max(L)-min(L), b)
    if best: break
b = best[1]; k = len(b)-1
for old in SH.glob(f'{ep}_short_*.mp4'): old.unlink()
for i in range(k):
    tmp = MP4/f'_g{i}.mp4'; concat(files[b[i]:b[i+1]], tmp, first=3*i); o = SH/f'{ep}_short_{i+1}.mp4'
    vf = '[0:v]split[a][c];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:6,eq=brightness=-0.14[bg];[c]crop=1440:1080,scale=1080:810[fg];[bg][fg]overlay=0:555[m];[m][1:v]overlay=0:0[v]'
    ff('-i', tmp, '-i', banner(i+1, k), '-filter_complex', vf, '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', 21, '-maxrate', '7M', '-bufsize', '14M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', o)
    tmp.unlink(); log(f'{o.name} scenes {b[i]}-{b[i+1]-1} {dur(o):.1f}s')
log('ALL DONE')
