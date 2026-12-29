"""Đóng gói một tập ĐÃ DUYỆT: thumbnail, ảnh bìa, đẩy video lên kho đăng, báo sổ cho máy đăng. Chạy lại được."""
import sys, pathlib, subprocess, json
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path[:0] = [str(_a/'engine')]; break
import paths

TOOLS = pathlib.Path(__file__).resolve().parent


def step(script, *args): subprocess.run([sys.executable, '-X', 'utf8', str(TOOLS/script), *args], check=True)


def main(ep):
    pub = paths.SERIES_DIR/'publish'
    if not list((pub/'thumbs').glob(f'{ep}-*.jpg')): step('thumb_art.py', ep)
    step('bake_thumb.py', ep)
    step('publish.py', 'push', '--ep', ep)                            # tự từ chối nếu chưa qua kiểm tra kỹ thuật
    if f'output/{ep}_FULL.mp4' not in json.loads((pub/'manifest.json').read_text('utf-8')): raise SystemExit('chưa có video full trên Release')
    import control
    control.publish_commit(ep)
    try:                                                              # manifest của tập: hỏng thì không làm hỏng việc đóng gói
        sys.path.append(str(paths.ROOT)); from core import db, epmanifest
        con = db.connect(); epmanifest.build(con, paths.WORK.parent/'manifests', paths.SERIES, ep); con.close()
    except Exception as e:  # noqa
        print('chưa ghi được manifest:', e)


if __name__ == '__main__': main(sys.argv[1])
