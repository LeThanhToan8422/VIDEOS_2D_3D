"""Chạy cả tập qua đêm, an toàn và chạy tiếp được.   python run_ep.py ep01 [scene04 scene05 ...] [--force]

- Cảnh nào đã có output/<ep>_<scene>.mp4 mới hơn build.py / dur.json / engine/play.py thì BỎ QUA (chạy lại sau khi tắt máy không mất gì).
- Khung đã render được GIỮ LẠI và render tiếp (play.render bỏ qua khung đã có). Chỉ xóa khung khi mp4 đã ghép xong.
- Mỗi bước kiểm tra kết quả (mix.wav, đủ số khung, ffmpeg ok, độ dài mp4 khớp số khung). Lỗi -> thử lại, vẫn lỗi thì ghi FAILED rồi sang cảnh sau.
- Ghép FULL + Shorts CHỈ KHI đủ 8 cảnh. Trạng thái ghi vào C:\\Users\\as\\tdk_work\\run_<ep>.status.txt (buổi sáng đọc file này).
"""
import sys, pathlib, subprocess, time, re, shutil, traceback
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
ep = sys.argv[1] if len(sys.argv) > 1 else 'ep01'
args = [a for a in sys.argv[2:] if not a.startswith('--')]; FORCE = '--force' in sys.argv
SCENES = args or ['scene%02d' % i for i in range(1, 9)]
import renderq
if renderq.published(ep): sys.exit(f'{ep} đã đăng hoặc đã hẹn lịch: không render lại (đăng lại sẽ trùng).')
SER = paths.SERIES_DIR; ROOT = SER.parents[1]; OUT = SER/'output'; OUT.mkdir(exist_ok=True)
WORKD = paths.WORK.parent; WORKD.mkdir(parents=True, exist_ok=True)
STATUS = WORKD/f'run_{ep}.status.txt'; PY = sys.executable


def log(msg):
    line = time.strftime('%H:%M:%S ') + msg; print(line, flush=True)
    with open(STATUS, 'a', encoding='utf8') as f: f.write(line + '\n')


def run(cmd, cwd, tag):
    with open(WORKD/f'{tag}.log', 'a', encoding='utf8') as f:
        f.write(f'\n=== {time.ctime()} {" ".join(map(str, cmd))}\n'); f.flush()
        return subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT).returncode == 0


def probe(p):
    try: return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]).decode().strip())
    except Exception: return 0.0


def do_scene(sc):
    d = SER/'episodes'/ep/sc; fr = pathlib.Path(paths.work(ep, sc, 'frames')); mp4 = OUT/f'{ep}_{sc}.mp4'; mix = d/'audio'/'mix.wav'; dj = d/'audio'/'dur.json'
    newest = max(p.stat().st_mtime for p in (d/'build.py', dj, *([ROOT/'engine'/'play.py'] if 'play.run' in (d/'build.py').read_text(encoding='utf8') else [])) if p.exists())
    if mp4.exists() and not FORCE and mp4.stat().st_mtime > newest: log(f'{sc}: da xong, bo qua'); return True
    if not mix.exists() or mix.stat().st_mtime < dj.stat().st_mtime or FORCE:  # 1. am thanh
        if not any(run([PY, 'audio.py'], d, f'audio_{sc}') and mix.exists() for _ in range(2)): log(f'{sc}: FAILED audio (xem audio_{sc}.log)'); return False
    out = subprocess.run([PY, 'build.py', 'info'], cwd=d, capture_output=True, text=True).stdout  # 2. so khung
    m = re.match(r'\s*([\d.]+)\s+(\d+)', out)
    if not m: log(f'{sc}: FAILED build.py info: {out[:200]}'); return False
    N = int(m.group(2))
    if FORCE: shutil.rmtree(fr, ignore_errors=True)
    fr.mkdir(parents=True, exist_ok=True)
    code = max([newest] + [p.stat().st_mtime for p in (*(ROOT/'engine').glob('*.py'), SER/'characters.py', d.parent/'shared.py') if p.exists()])
    old = [p for p in fr.glob('*.png') if p.stat().st_mtime < code]      # khung ve bang ma cu: tron vao se lech hinh
    for p in old: p.unlink()
    if old: log(f'{sc}: bo {len(old)} khung cu hon ma ve')
    for p in sorted(fr.glob('*.png'))[-24:]: p.unlink()  # khung cuoi co the do dang (tat may) -> render lai
    for attempt in range(1, 4):  # 3. render, chi phan thieu
        log(f'{sc}: render lan {attempt}, da co {len(list(fr.glob("*.png")))}/{N}')
        run([PY, 'build.py', '0', str(N + 5)], d, f'render_{sc}')
        have = len(list(fr.glob('*.png')))
        if have >= N: break
    else: log(f'{sc}: FAILED render chi co {have}/{N} (xem render_{sc}.log)'); return False
    tmp = OUT/f'_{ep}_{sc}.tmp.mp4'  # 4. ghep
    if not run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', str(fr/'%05d.png'), '-i', str(mix), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', '-shortest', str(tmp)], d, f'mux_{sc}'): log(f'{sc}: FAILED ffmpeg'); return False
    dv = probe(tmp)
    if dv < 5 or abs(dv - N/24) > 1.0: log(f'{sc}: FAILED mp4 dai {dv:.1f}s, can {N/24:.1f}s'); tmp.unlink(missing_ok=True); return False
    tmp.replace(mp4); shutil.rmtree(fr, ignore_errors=True)
    log(f'{sc}: XONG {dv:.1f}s -> {mp4.name}'); return True


STATUS.write_text(''); (WORKD/f'run_{ep}.done').unlink(missing_ok=True)
log(f'BAT DAU {ep}: {" ".join(SCENES)}')
res = {}
for sc in SCENES:
    try: res[sc] = do_scene(sc)
    except Exception: log(f'{sc}: FAILED exception {traceback.format_exc()[-300:]}'); res[sc] = False
bad = [s for s, ok in res.items() if not ok]
missing = [s for s in ['scene%02d' % i for i in range(1, 9)] if not (OUT/f'{ep}_{s}.mp4').exists()]
fin = False
if missing: log(f'KHONG ghep FULL, thieu: {missing}')
else:
    fin = run([PY, str(SER/'tools'/'finalize_ep.py'), ep], ROOT, 'finalize')
    log('FULL + SHORTS ' + ('XONG' if fin else 'FAILED (xem finalize.log)'))
    full = OUT/f'{ep}_FULL.mp4'
    if fin and full.exists() and full.stat().st_size > 50e6 and list((OUT/'shorts').glob(f'{ep}_short_*.mp4')):
        for s_ in ['scene%02d' % i for i in range(1, 9)]:  # giai phong o dia: bo canh le sau khi da co FULL + Shorts
            try: (OUT/f'{ep}_{s_}.mp4').unlink()
            except OSError: pass
        log('da xoa canh le de tiet kiem o dia')
log('KET THUC' + (f' - LOI: {bad}' if bad else ' - khong loi'))
(WORKD/f'run_{ep}.done').write_text('done')
sys.exit(1 if bad or missing or not fin else 0)     # hang doi render dua vao ma thoat
