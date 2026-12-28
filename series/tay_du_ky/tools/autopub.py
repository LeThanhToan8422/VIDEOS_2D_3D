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
    if shorts and abs(total - probe(full)[0]) > 20: bad.append('tổng độ dài Shorts lệch bản full (ghép thiếu cảnh?)')
    return bad


if __name__ == '__main__':
    for e in sys.argv[1:]: print(e, problems(e) or 'đạt')
