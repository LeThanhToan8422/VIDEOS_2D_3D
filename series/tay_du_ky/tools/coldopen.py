"""Mở đầu bản full bằng đoạn hay nhất của chính tập đó, rồi quay lại từ đầu. Chỉ tập nào có episodes/epNN/coldopen.json mới dùng:
  {"scene": "scene04", "from": "l4", "to": "l5", "card": "Ít phút trước đó…"}
Không vẽ lại cảnh nào: cắt từ mp4 cảnh đã render rồi ghép trước bản full. Shorts không đổi."""
import sys, pathlib, subprocess, json, tempfile
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
from PIL import Image, ImageDraw, ImageFont

PAD = (.1, .35)          # giữ thêm trước câu đầu và sau câu cuối
FLASH = .3               # chớp trắng nối đoạn mở đầu với đầu tập
CARD_S = 1.8


def config(ep):
    f = paths.EPISODES/ep/'coldopen.json'
    return json.loads(f.read_text('utf-8')) if f.exists() else None


def span(ep, cfg):
    """(giây bắt đầu, giây kết thúc) trong mp4 của cảnh được chọn"""
    build = paths.EPISODES/ep/cfg['scene']/'build.py'
    r = subprocess.run([sys.executable, '-X', 'utf8', str(pathlib.Path(__file__).parent/'analytics.py'), '_scene', str(build)], capture_output=True, text=True, encoding='utf-8', check=True)
    lines = {x[0]: x for x in json.loads(next(x for x in r.stdout.splitlines() if x.startswith('@@'))[2:])['lines']}
    a, b = max(0, lines[cfg['from']][3] - PAD[0]), lines[cfg['to']][4] + PAD[1]
    if not 2 <= b - a <= 12: raise ValueError(f'{ep}: đoạn mở đầu dài {b - a:.1f}s, cần 2–12 giây')
    return a, b


def seconds(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]).decode().strip())


def card(text, path):
    im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im); font = ImageFont.truetype('arialbd.ttf', 62)
    w = d.textlength(text, font=font); x = (1920 - w)/2
    d.rounded_rectangle([x - 36, 52, x + w + 36, 152], 28, fill=(20, 16, 40, 215)); d.text((x, 68), text, font=font, fill=(255, 226, 90, 255)); im.save(path)


def prepend(source, start, end, body, out, text):
    """out = [đoạn source start..end] + chớp trắng + body (có thẻ chữ trong CARD_S giây đầu)"""
    n = end - start; off = n - FLASH
    with tempfile.TemporaryDirectory() as tmp:
        png = pathlib.Path(tmp)/'card.png'; card(text, png)
        fc = (f'[0:v]fps=24,format=yuv420p,settb=AVTB[a];[1:v]fps=24,format=yuv420p,settb=AVTB[b];[a][b]xfade=transition=fadewhite:duration={FLASH}:offset={off:.3f}[x];'
              f"[x][2:v]overlay=enable='between(t,{n:.3f},{n + CARD_S:.3f})'[v];[0:a]aresample=48000[c];[1:a]aresample=48000[d];[c][d]acrossfade=d={FLASH}[s]")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{start:.3f}', '-t', f'{n:.3f}', '-i', str(source), '-i', str(body), '-i', str(png), '-filter_complex', fc,
                        '-map', '[v]', '-map', '[s]', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', str(out)], check=True)


def shift(ep):
    """số giây bản full bị đẩy lùi vì đoạn mở đầu (để bản đồ giây -> câu thoại vẫn đúng)"""
    cfg = config(ep)
    if not cfg: return 0
    a, b = span(ep, cfg); return b - a - FLASH
