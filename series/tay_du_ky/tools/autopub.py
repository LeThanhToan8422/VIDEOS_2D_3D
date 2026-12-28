"""Kiểm tra kỹ thuật trước khi TỰ ĐĂNG (không thay được người xem: chỉ bắt lỗi rõ ràng như thiếu file, mất tiếng, video cụt).

  python -X utf8 series/tay_du_ky/tools/autopub.py ep08      # in lỗi (nếu có)
"""
import sys, pathlib, subprocess, re
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths

OUT = paths.SERIES_DIR/'output'


def probe(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-vn', '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True, errors='replace')
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', r.stderr); v = re.search(r'mean_volume: (-?[\d.]+) dB', r.stderr)
    return (int(d[1])*3600 + int(d[2])*60 + float(d[3]) if d else 0), (float(v[1]) if v else -99), r.returncode


def picture(f, dur):
    """man hinh den >= 3s hoac dung hinh >= 8s (bo qua mo dau/ket tap)"""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-an', '-vf', 'scale=320:-2,blackdetect=d=3:pix_th=0.08,freezedetect=n=-60dB:d=8', '-f', 'null', '-'],
                       capture_output=True, text=True, errors='replace')
    bad = [f'đen hình tại {float(a):.0f}s ({float(c):.0f}s)' for a, b, c in re.findall(r'black_start:([\d.]+) black_end:([\d.]+) black_duration:([\d.]+)', r.stderr) if float(a) > 1 and float(b) < dur - 1]
    bad += [f'đứng hình tại {float(a):.0f}s' for a in re.findall(r'freeze_start: ([\d.]+)', r.stderr) if 1 < float(a) < dur - 10]
    return [f'{f.name}: {x}' for x in bad[:3]] + (['không quét được hình'] if r.returncode else [])


def problems(ep):
    bad = []
    st = paths.WORK.parent/f'run_{ep}.status.txt'
    if st.exists():
        last = (st.read_text(encoding='utf-8', errors='replace').strip().splitlines() or [''])[-1]
        if 'KET THUC - khong loi' not in last: bad.append(f'render chưa kết thúc sạch: {last[:80]}')
    full = OUT/f'{ep}_FULL.mp4'; shorts = sorted((OUT/'shorts').glob(f'{ep}_short_*.mp4'))
    if not full.exists(): return bad + ['thiếu video full']
    if len(shorts) < 2: bad.append(f'chỉ có {len(shorts)} Short')
    total = 0
    for f, lo, hi in [(full, 300, 900)] + [(s, 45, 180) for s in shorts]:
        dur, vol, code = probe(f)
        if f != full: total += dur
        if code: bad.append(f'{f.name}: file hỏng')
        elif not lo <= dur <= hi: bad.append(f'{f.name}: dài {dur:.0f}s, ngoài khoảng {lo}-{hi}s')
        elif vol < -40: bad.append(f'{f.name}: gần như không có tiếng ({vol} dB)')
    if not bad: bad += picture(full, probe(full)[0])
    if shorts and abs(total - probe(full)[0]) > 20: bad.append('tổng độ dài Shorts lệch bản full (ghép thiếu cảnh?)')
    return bad


if __name__ == '__main__':
    for e in sys.argv[1:]: print(e, problems(e) or 'đạt')
