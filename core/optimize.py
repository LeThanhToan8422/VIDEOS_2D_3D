"""Tối ưu (đặc tả §30, Phase 6): đo thời gian render, dung lượng, lượt gọi Claude, hiệu quả từng dạng bài; đề xuất. Chỉ đọc, không xoá gì."""
import datetime as dt, pathlib, statistics
from core import analytics, budget, importer, render


def render_hours(work):
    """{'series_epNN': giờ} từ các lượt render chạy một mạch và xong"""
    out = {}
    for f in sorted(pathlib.Path(work).glob('run_*.log')):
        lines = f.read_text('utf-8', 'replace').splitlines()
        marks = lambda tag: [dt.datetime.fromisoformat(x[len(tag):-3]) for x in lines if x.startswith(tag)]
        began, ended = marks(render.BEGIN), marks(render.END)
        if len(began) == 1 and ended: out[f.stem[4:]] = round((ended[-1] - began[0]).total_seconds()/3600, 2)      # chạy tiếp không phản ánh cả tập
    return out


def size_gb(*paths):
    return round(sum(f.stat().st_size for p in paths if p.exists() for f in p.rglob('*') if f.is_file())/1e9, 1)


def report(con, work, root=importer.ROOT):
    hours = render_hours(work); calls = budget.by_role(con); tips = []
    videos = size_gb(*(root/'series').glob('*/output')); temp = size_gb(pathlib.Path(work))
    views = analytics.latest(con, 'youtube')
    short = [v for k, v in views.items() if '-s' in k]; full = [v for k, v in views.items() if k.endswith('-full')]
    fmt = None
    if len(short) >= 5 and len(full) >= 5:
        fmt = dict(short=statistics.median(short), full=statistics.median(full))
        if fmt['short'] >= 3*max(1, fmt['full']): tips.append(f"YouTube: Short trung vị {fmt['short']:.0f} view, bản full {fmt['full']:.0f}: nên thử nghiệm mở đầu/ảnh bìa cho bản full trước khi làm thêm bản full dài")
    if hours and statistics.median(hours.values()) > 4: tips.append(f'render trung vị {statistics.median(hours.values()):.1f} giờ/tập: là khâu chậm nhất')
    if temp > 20: tips.append(f'thư mục làm việc chiếm {temp} GB: xem lại khung tạm')
    if calls: tips.append(f'gọi Claude nhiều nhất trong 7 ngày: {next(iter(calls))} ({next(iter(calls.values()))} lượt)')
    return dict(render_hours=hours, claude_calls_7d=calls, videos_gb=videos, work_gb=temp, format_median=fmt, tips=tips)
