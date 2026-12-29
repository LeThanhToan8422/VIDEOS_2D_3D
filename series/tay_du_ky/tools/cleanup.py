"""Xoá video trên máy của tập ĐÃ công khai (người dùng cho phép, 2026-12-29). Chỉ xoá khi: mọi phần đã 'uploaded' trên YouTube,
ngày đăng đã qua ít nhất 2 ngày, và bản trên GitHub Release còn đó với đúng kích thước. Cần lại thì publish.ensure() tải về.

  python -X utf8 series/tay_du_ky/tools/cleanup.py          # chỉ liệt kê
  python -X utf8 series/tay_du_ky/tools/cleanup.py --go     # xoá
"""
import sys, pathlib, json, subprocess, datetime as dt
import requests
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths, publish


def origin_state(se):
    subprocess.run(['git', '-C', str(paths.ROOT), 'fetch', '-q'], capture_output=True, timeout=90)
    r = subprocess.run(['git', '-C', str(paths.ROOT), 'show', f'origin/master:series/{se.id}/publish/state.json'], capture_output=True, text=True, encoding='utf-8', timeout=30)
    return json.loads(r.stdout) if not r.returncode else {}


def kept_online(rel, se, size):
    try: r = requests.head(publish.asset_url(rel, se), allow_redirects=True, timeout=30)
    except requests.RequestException: return False
    return r.status_code == 200 and int(r.headers.get('Content-Length', -1)) == size


def run(go=False, log=print):
    freed = 0; limit = (dt.date.today() - dt.timedelta(days=2)).isoformat()
    for se in publish.all_series():
        if not (se.dir/'output').exists(): continue
        state = None
        for full in sorted((se.dir/'output').glob('ep??_FULL.mp4')):
            ep = full.name[:4]; state = origin_state(se) if state is None else state
            files = [full] + sorted((se.dir/'output'/'shorts').glob(f'{ep}_short_*.mp4'))
            ids = [f'{ep}-full'] + [f'{ep}-s{f.stem.rsplit("_", 1)[1]}' for f in files[1:]]
            day = state.get('days', {}).get(ep)
            if not day or day > limit or any(state.get(i, {}).get('youtube', {}).get('state') != 'uploaded' for i in ids): continue
            if not all(kept_online(f.relative_to(se.dir).as_posix(), se, f.stat().st_size) for f in files): continue
            size = sum(f.stat().st_size for f in files)
            if go:
                for f in files: f.unlink()
            freed += size; log(f'{se.id} {ep}: {"đã xoá" if go else "xoá được"} {len(files)} file, {size/1e6:.0f} MB (bản trên GitHub vẫn còn)')
    return freed


if __name__ == '__main__':
    print(f'{run("--go" in sys.argv)/1e9:.2f} GB')
