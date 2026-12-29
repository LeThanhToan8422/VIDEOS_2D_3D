"""Tối ưu (đặc tả §30, Phase 6): đo thời gian render, dung lượng, lượt gọi Claude, hiệu quả từng dạng bài; đề xuất. Chỉ đọc, không xoá gì."""
import datetime as dt, pathlib, re, statistics
from core import analytics, budget, importer


def render_hours(work):
    """{tập: giờ} từ các lượt render đã KẾT THÚC"""
    out = {}
    for f in sorted(pathlib.Path(work).glob('run_*.status.txt')):
        lines = f.read_text('utf-8', 'replace').splitlines()
        if not lines or 'KET THUC - khong loi' not in lines[-1] or any('bo qua' in x for x in lines): continue      # lượt chạy tiếp không phản ánh cả tập
        t = [dt.datetime.strptime(x[:8], '%H:%M:%S') for x in (lines[0], lines[-1]) if re.match(r'\d\d:\d\d:\d\d', x)]
        if len(t) == 2: out[f.name[4:-11]] = round(((t[1] - t[0]).total_seconds() % 86400)/3600, 2)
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
