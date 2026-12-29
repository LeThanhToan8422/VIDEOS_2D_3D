"""Bộ mẫu video lỗi cố định cho cửa chặn kỹ thuật (đặc tả 2.1 §P2.2): tạo bằng ffmpeg, đo và chấm bằng đúng mã đang dùng.
Đổi ngưỡng hay đổi bộ đo thì chạy lại: mẫu tốt phải đạt, mẫu lỗi phải bị chặn."""
import pathlib, subprocess, tempfile
from core import config, qa

GOOD_V = 'testsrc2=size=1080x1920:rate=24:duration=12'
TONE = 'sine=frequency=440:duration=12'
# tên: (nguồn hình, nguồn tiếng hoặc None, phải đạt?)
CASES = {'tot': (GOOD_V, TONE, True),
         'den_hinh': ('color=c=black:size=1080x1920:rate=24:duration=12', TONE, False),
         'im_lang': (GOOD_V, 'anullsrc=duration=12', False),
         'mat_tieng': (GOOD_V, None, False),
         'sai_khung': ('testsrc2=size=1280x720:rate=24:duration=12', TONE, False),
         'sai_fps': ('testsrc2=size=1080x1920:rate=30:duration=12', TONE, False),
         'qua_ngan': ('testsrc2=size=1080x1920:rate=24:duration=3', 'sine=frequency=440:duration=3', False)}


def make(path, video, audio):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', video, *(['-f', 'lavfi', '-i', audio, '-shortest', '-c:a', 'aac'] if audio else []),
           '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-threads', '2', str(path)]
    subprocess.run(cmd, check=True, timeout=600, creationflags=getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0))


def run(con, cases=CASES, maker=make, measure=qa.measure):
    """(đạt hết?, {tên: lỗi chặn})"""
    limits = config.get(con, 'qa.limits'); out = {}; ok = True
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for name, (video, audio, good) in cases.items():
            f = pathlib.Path(tmp)/f'{name}.mp4'; maker(f, video, audio); out[name] = qa.judge(measure(f), 'short', limits)[0]
            ok = ok and (not out[name]) == good
    return ok, out
