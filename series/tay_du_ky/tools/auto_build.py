"""Kịch bản đã duyệt (TAY_DU_KY_MUA_2) -> spec -> giọng đọc -> dựng thử từng cảnh -> vào hàng chờ render. Không cần người.

  python -X utf8 series/tay_du_ky/tools/auto_build.py          # dựng một tập đang chờ (tốn token gói Claude)
Mỗi tập lưu tình trạng ở episodes/epNN/auto.json; hỏng 3 lần thì dừng và báo Sếp. Chỉ dựng được cảnh thoại
với nhân vật và nền đã có (biên kịch được dặn chỉ dùng những thứ đó).
"""
import sys, pathlib, json, os, subprocess
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths, renderq, quota

SD = paths.SERIES_DIR; TOOLS = SD/'tools'; SCRIPTS = SD/'TAY_DU_KY_MUA_2'; MAX_TRIES = 3
VENV = pathlib.Path(os.environ.get('TDK_TTS_PYTHON', r'C:\Users\as\tdk01\.venv\Scripts\python.exe'))
LOW = getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0)
SCENES = ['scene%02d' % i for i in range(1, 9)]


def state(ep):
    try: return json.loads((paths.EPISODES/ep/'auto.json').read_text('utf-8'))
    except (OSError, ValueError): return {}


def save(ep, **kw):
    d = paths.EPISODES/ep; d.mkdir(parents=True, exist_ok=True)
    (d/'auto.json').write_text(json.dumps(dict(state(ep), **kw), ensure_ascii=False, indent=1), 'utf-8')


def scripts():
    return [(f'ep{int(f.name[4:6]):02d}', f) for f in sorted(SCRIPTS.glob('TAP_*.md'))]


def pending():
    return [(ep, f) for ep, f in scripts() if not state(ep).get('ready') and state(ep).get('tries', 0) < MAX_TRIES
            and not renderq.published(ep) and not renderq.full(ep).exists()]


def broken():
    return {ep: state(ep).get('error', '') for ep, _ in scripts() if not state(ep).get('ready') and state(ep).get('tries', 0) >= MAX_TRIES}


def sh(args, cwd, timeout=3600, env=None):
    r = subprocess.run([str(a) for a in args], cwd=str(cwd), capture_output=True, text=True, encoding='utf-8', errors='replace',
                       timeout=timeout, creationflags=LOW, env=dict(os.environ, PYTHONIOENCODING='utf8', PYTHONUTF8='1', **(env or {})))
    if r.returncode: raise RuntimeError(f'{pathlib.Path(str(args[-1])).name}: {(r.stderr or r.stdout)[-400:]}')
    return r.stdout


def build(ep, md, log=print):
    py = [sys.executable, '-X', 'utf8']; spec = paths.EPISODES/ep/'spec.txt'
    log(f'{ep}: dựng cảnh từ kịch bản…')
    sh(py + [TOOLS/'build_scenes.py', ep] + ([] if spec.exists() else ['--kich-ban', md]), paths.ROOT)
    if not VENV.exists(): raise RuntimeError(f'không thấy môi trường giọng đọc: {VENV}')
    log(f'{ep}: đang đọc giọng…')
    sh([VENV, TOOLS/'tts_ep.py', ep], paths.ROOT, timeout=3*3600, env=dict(PHONEMIZER_ESPEAK_LIBRARY='C:/Program Files/eSpeak NG/libespeak-ng.dll'))
    sh(py + [TOOLS/'tts_ep.py', ep, '--tighten'], paths.ROOT)
    for sc in SCENES:                                           # nội quy: thử tiếng + 1 khung cho MỌI cảnh trước khi render
        d = paths.EPISODES/ep/sc
        sh(py + ['audio.py'], d); sh(py + ['build.py', 'info'], d); sh(py + ['build.py', '0', '1'], d)
    renderq.add(ep); save(ep, ready=True, error='')
    log(f'{ep}: dựng xong, đã vào hàng chờ render.')


def run(log=print):
    todo = pending()
    if not todo: return False
    ep, md = todo[0]
    try: build(ep, md, log)
    except quota.Paused: raise
    except Exception as e:  # noqa
        if quota.until(): raise quota.Paused(quota.text())      # lỗi từ bước gọi Claude ở tiến trình con: không tính lượt
        save(ep, tries=state(ep).get('tries', 0) + 1, error=str(e)[-300:]); log(f'{ep}: dựng lỗi: {str(e)[-250:]}')
    return True


if __name__ == '__main__':
    if len(sys.argv) < 2: print(run()); sys.exit()
    ep = sys.argv[1]; md = dict(scripts()).get(ep)                   # điều phối gọi: đúng một tập, mã 75 = để sau
    if not md: sys.exit(f'{ep}: không có kịch bản đã duyệt')
    try: build(ep, md)
    except quota.Paused as e: print(e); sys.exit(75)
    except Exception:
        if quota.until(): print(quota.text()); sys.exit(75)
        raise
