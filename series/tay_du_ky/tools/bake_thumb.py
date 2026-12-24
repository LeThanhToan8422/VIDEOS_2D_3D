"""Chèn thumbnail làm khung đầu (~0,2 giây) của video để Buffer (Facebook/TikTok) lấy làm ảnh bìa (Buffer không nhận ảnh riêng, chỉ chọn khung theo thumbnailOffset).
Không mã hóa lại phim: tạo clip mở đầu cùng thông số rồi nối bằng -c copy (vài giây).
  python -X utf8 series/tay_du_ky/tools/bake_thumb.py ep01 [ep02 ...]      ghi đè output/epXX_FULL.mp4 và output/shorts/epXX_short_N.mp4
Đánh dấu file đã chèn trong publish/baked.json (kèm kích thước) để chạy lại không chèn 2 lần."""
import sys, pathlib, subprocess, json, shutil, tempfile
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paths, publish

FF = shutil.which('ffmpeg') or 'ffmpeg'
BAKED = publish.PUB/'baked.json'
FRAMES = 5


def bake(video, thumb):
    video = pathlib.Path(video); tmp = pathlib.Path(tempfile.mkdtemp(prefix='bake_'))
    try:
        probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(video)], capture_output=True, text=True, check=True).stdout.strip()
        w, h = map(int, probe.split(','))
        intro = tmp/'intro.mp4'
        subprocess.run([FF, '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '24', '-i', str(thumb), '-f', 'lavfi', '-t', f'{FRAMES/24:.5f}', '-i', 'anullsrc=r=48000:cl=mono',
                        '-frames:v', str(FRAMES), '-vf', f'scale={w}:{h},format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-crf', '14', '-r', '24',
                        '-video_track_timescale', '12288', '-c:a', 'aac', '-ar', '48000', '-ac', '1', '-shortest', str(intro)], check=True)
        lst = tmp/'l.txt'; lst.write_text(f"file '{intro.as_posix()}'\nfile '{video.resolve().as_posix()}'\n", encoding='utf-8')
        out = tmp/'out.mp4'
        subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', '-movflags', '+faststart', str(out)], check=True)
        shutil.move(str(out), str(video))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(eps):
    done = json.loads(BAKED.read_text()) if BAKED.exists() else {}
    for it in publish.items():
        if eps and it['ep'] not in eps: continue
        f = publish.local(it['file']); th = publish.PUB/'thumbs'/f"{it['id']}.jpg"
        if not f.exists() or not th.exists(): print('bỏ qua', it['id']); continue
        if done.get(it['file']) == f.stat().st_size: print('đã chèn', it['id']); continue
        bake(f, th); done[it['file']] = f.stat().st_size; BAKED.write_text(json.dumps(done, indent=1)); print('ok', it['id'], f.stat().st_size // 10**6, 'MB')


if __name__ == '__main__':
    main(sys.argv[1:])
