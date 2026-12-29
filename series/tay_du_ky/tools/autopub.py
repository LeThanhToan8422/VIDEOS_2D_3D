"""Kiểm tra kỹ thuật trước khi đăng (không thay được người xem: không nghe được giọng đọc sai, không chấm được hài).
Máy đo đạt rồi thì Claude xem khung hình (visual.py, tốn token).
Máy bắt: thiếu/hỏng file, sai khung hình, lệch tiếng-hình, mất tiếng, tiếng quá nhỏ, im lặng dài, đen hình, đứng hình, video cụt.

  python -X utf8 series/tay_du_ky/tools/autopub.py ep08      # in lỗi (nếu có)
"""
import sys, pathlib, subprocess, re, json
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths

OUT = paths.SERIES_DIR/'output'


def probe(f):
    """(dài giây, âm lượng trung bình dB, các quãng im >= 5s [(bắt đầu, dài)], mã lỗi)"""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-vn', '-af', 'silencedetect=n=-45dB:d=5,volumedetect', '-f', 'null', '-'], capture_output=True, text=True, errors='replace')
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', r.stderr); v = re.search(r'mean_volume: (-?[\d.]+) dB', r.stderr)
    quiet = [(float(end) - float(n), float(n)) for end, n in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', r.stderr)]
    return (int(d[1])*3600 + int(d[2])*60 + float(d[3]) if d else 0), (float(v[1]) if v else -99), quiet, r.returncode


def streams(f, size):
    """đúng khung hình, 24 hình/giây, có đường tiếng và tiếng dài bằng hình"""
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate,duration', '-of', 'json', str(f)], capture_output=True, text=True, errors='replace')
    try: got = {x['codec_type']: x for x in json.loads(r.stdout)['streams']}
    except (ValueError, KeyError): return ['không đọc được thông tin video']
    v = got.get('video'); a = got.get('audio')
    if not v: return ['không có hình']
    if not a: return ['không có đường tiếng']
    bad = []
    if (v.get('width'), v.get('height')) != size: bad.append(f"khung {v.get('width')}x{v.get('height')}, cần {size[0]}x{size[1]}")
    if v.get('r_frame_rate') != '24/1': bad.append(f"{v.get('r_frame_rate')} hình/giây, cần 24")
    gap = abs(float(v.get('duration') or 0) - float(a.get('duration') or 0))
    if gap > 0.5: bad.append(f'tiếng và hình lệch nhau {gap:.1f}s')
    return bad


def probe_dur(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except ValueError: return 0


def picture(f, dur):
    """man hinh den >= 3s hoac dung hinh >= 8s (bo qua mo dau/ket tap)"""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-an', '-vf', 'scale=320:-2,blackdetect=d=3:pix_th=0.08,freezedetect=n=-60dB:d=8', '-f', 'null', '-'],
                       capture_output=True, text=True, errors='replace')
    bad = [f'đen hình tại {float(a):.0f}s ({float(c):.0f}s)' for a, b, c in re.findall(r'black_start:([\d.]+) black_end:([\d.]+) black_duration:([\d.]+)', r.stderr) if float(a) > 1 and float(b) < dur - 1]
    bad += [f'đứng hình tại {float(a):.0f}s' for a in re.findall(r'freeze_start: ([\d.]+)', r.stderr) if 1 < float(a) < dur - 10]
    return [f'{f.name}: {x}' for x in bad[:3]] + (['không quét được hình'] if r.returncode else [])


def problems(ep, look=True):
    bad = []
    st = paths.WORK.parent/f'run_{ep}.status.txt'
    if st.exists():
        last = (st.read_text(encoding='utf-8', errors='replace').strip().splitlines() or [''])[-1]
        if 'KET THUC - khong loi' not in last: bad.append(f'render chưa kết thúc sạch: {last[:80]}')
    full = OUT/f'{ep}_FULL.mp4'; shorts = sorted((OUT/'shorts').glob(f'{ep}_short_*.mp4'))
    if not full.exists(): return bad + ['thiếu video full']
    if len(shorts) < 2: bad.append(f'chỉ có {len(shorts)} Short')
    total = 0; full_dur = 0
    for f, lo, hi, size in [(full, 300, 900, (1920, 1080))] + [(x, 45, 180, (1080, 1920)) for x in shorts]:
        dur, vol, quiet, code = probe(f)
        if f == full: full_dur = dur
        else: total += dur
        mine = []
        if code: mine = ['file hỏng']
        else:
            mine = streams(f, size)
            if not lo <= dur <= hi: mine.append(f'dài {dur:.0f}s, ngoài khoảng {lo}-{hi}s')
            if vol < -25: mine.append(f'tiếng quá nhỏ ({vol} dB, bình thường khoảng -15)')
            mine += [f'im lặng {n:.0f}s tại {at:.0f}s' for at, n in quiet if at > 1 and at + n < dur - 3][:3]
        bad += [f'{f.name}: {x}' for x in mine]
    if not bad:
        for f in [full] + shorts: bad += picture(f, probe_dur(f))
    if shorts and abs(total - full_dur) > 20: bad.append('tổng độ dài Shorts lệch bản full (ghép thiếu cảnh?)')
    if look and not bad:                         # máy đo đạt rồi mới tốn token cho Claude xem hình
        try:
            import visual; bad += visual.problems(ep)
        except Exception as e:  # noqa           # không xem được thì KHÔNG coi là đạt
            bad.append(f'không xem được hình: {e}')
    return bad


if __name__ == '__main__':
    for e in sys.argv[1:]: print(e, problems(e) or 'đạt')
