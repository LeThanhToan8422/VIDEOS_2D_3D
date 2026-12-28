"""Bảng điều khiển: đọc trạng thái trong repo -> output/dashboard.html (chỉ xem, không gọi AI, không tốn phí).

  python -X utf8 series/tay_du_ky/tools/dashboard.py [--open] [--offline]
"""
import sys, pathlib, json, html, argparse, subprocess, datetime as dt, webbrowser, time
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths

ROOT = paths.ROOT; SD = paths.SERIES_DIR; PUB = SD/'publish'; WORK = paths.WORK.parent
OUT = SD/'output'/'dashboard.html'; PLATS = ('youtube', 'facebook', 'tiktok')


def jread(f, d):
    try: return json.loads(f.read_text(encoding='utf-8'))
    except (OSError, ValueError): return d


def remote(rel, fetched):
    """GitHub Actions ghi state/stats len origin -> doc ban do, gop voi ban tren may (khong dung toi file local)"""
    loc = jread(PUB/rel, {})
    if not fetched: return loc
    r = subprocess.run(['git', '-C', str(ROOT), 'show', f'origin/master:series/{paths.SERIES}/publish/{rel}'], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: return loc
    out = json.loads(r.stdout)
    for k, v in loc.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict): out[k] = {**out[k], **v}
        else: out.setdefault(k, v)
    return out


def tail(f):
    try: return f.read_text(encoding='utf-8', errors='replace').strip().splitlines()
    except OSError: return []


def build(offline=False):
    fetched = not offline and subprocess.run(['git', '-C', str(ROOT), 'fetch', '-q'], capture_output=True, timeout=60).returncode == 0
    st = remote('state.json', fetched); hist = remote('stats.json', fetched); man = jread(PUB/'manifest.json', {})
    today = dt.date.today(); days = st.get('days', {}); e = html.escape
    day = sorted(hist)[-1] if hist else None; vids = hist[day]['videos'] if day else {}
    rows = []; errors = []; todo = []; unsched = 0; rendering = []
    for n in range(1, 21):
        ep = f'ep{n:02d}'
        script = any((SD/'TAY_DU_KY_MUA_1').glob(f'TAP_{n:02d}_*.md'))
        scenes = len(list((paths.EPISODES/ep).glob('scene*/build.py')))
        status = tail(WORK/f'run_{ep}.status.txt'); pushed = f'output/{ep}_FULL.mp4' in man; video = pushed or (SD/'output'/f'{ep}_FULL.mp4').exists()
        if status and not video and 'KET THUC' not in status[-1]: rendering.append((ep, status[-1]))
        if status and not video and 'LOI:' in status[-1]: errors.append(f'{ep}: render lỗi – {status[-1]}')
        posts = {k: v for k, v in st.items() if k.startswith(ep+'-')}
        for k, v in posts.items():
            errors += [f'{k} / {p}: {s.get("error", "")[:120]}' for p, s in v.items() if s.get('state') == 'error']
        if pushed and ep not in days: unsched += 1
        views = sum(v['views'] for k, v in vids.items() if k.startswith(ep+'-'))
        when = days.get(ep)
        rows.append((ep, script, f'{scenes} cảnh' if scenes else '–', video, pushed,
                     (f'{when[8:]}/{when[5:7]}' + (' (đã tới ngày)' if when <= today.isoformat() else '')) if when and posts else '–',
                     str(views) if any(k.startswith(ep+'-') for k in vids) else '–'))
    last = max([dt.date.fromisoformat(d) for d in days.values()] or [today]); stock = max(last, today) + dt.timedelta(days=unsched)
    left = (stock-today).days
    if left <= 5: todo.append(f'Video đã đẩy lên chỉ đủ đăng đến {stock:%d/%m} (còn {left} ngày). Cần render và đẩy thêm.')
    if not day: todo.append('Chưa có số liệu YouTube: chạy analytics.py collect.')
    elif hist[day]['analytics_error']: todo.append('Chưa lấy được tỉ lệ giữ chân: chạy publish.py auth và bật YouTube Analytics API.')
    if errors: todo.append(f'Có {len(errors)} lỗi, xem mục Lỗi.')

    pub = [v for v in vids.values() if v['public']]
    queued = sum(1 for k, v in st.items() if k != 'days' for p in PLATS if v.get(p, {}).get('state') in ('uploaded', 'queued'))
    link = lambda rel: f'<a href="../{rel}">{pathlib.Path(rel).name}</a>'
    depts = [
        ('Biên kịch', f'{sum(r[1] for r in rows)}/20 tập có kịch bản', 'Viết tay. Chưa tự động.', 'TAY_DU_KY_MUA_1'),
        ('Sản xuất', (f'Đang làm {rendering[-1][0]}: {rendering[-1][1]}' if rendering else 'Không có tập đang dở'), f'{sum(r[3] for r in rows)} tập đã ra video.', 'docs/DESIGN_RULES.md'),
        ('Kiểm duyệt', 'Làm thủ công', 'Mọi hạng mục từ 9/10 mới đạt.', 'docs/REVIEW_LOG.md'),
        ('Đăng bài', f'{queued} bài đã gửi lên nền tảng', f'Đủ video đến {stock:%d/%m}. Chưa kiểm tra bài có lên thật.', 'publish/state.json'),
        ('Phân tích', (f'{sum(v["views"] for v in pub)} view / {len(pub)} video công khai' if day else 'Chưa có số liệu'), f'Số liệu ngày {day}.' if day else '', 'publish/reports/latest.md'),
    ]
    cards = ''.join(f'<div class="card"><h3>{e(a)}</h3><p class="big">{e(b)}</p><p>{e(c)}</p>' + (link(r) if (SD/r).exists() else '') + '</div>' for a, b, c, r in depts)
    mark = lambda ok: '<span class="ok">✔</span>' if ok else '–'
    table = ''.join(f'<tr><td>{a}</td><td>{mark(b)}</td><td>{c}</td><td>{mark(d)}</td><td>{mark(x)}</td><td>{f}</td><td>{g}</td></tr>' for a, b, c, d, x, f, g in rows)
    ul = lambda items, none: '<ul>' + ''.join(f'<li>{e(i)}</li>' for i in items) + '</ul>' if items else f'<p>{none}</p>'
    note = '' if fetched else ' Không kết nối được GitHub, đang hiện dữ liệu trên máy.'
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(f'''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta http-equiv="refresh" content="60"><title>Bảng điều khiển</title><style>
body{{font:15px system-ui,sans-serif;margin:24px auto;max-width:1000px;padding:0 16px;background:#f6f5f2;color:#222}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}}
.card{{background:#fff;border:1px solid #ddd;border-radius:10px;padding:12px}} h3{{margin:0 0 6px}} .big{{font-weight:600}}
.todo{{background:#fff4d6;border:1px solid #e8c766;border-radius:10px;padding:4px 16px}}
table{{width:100%;border-collapse:collapse;background:#fff}} td,th{{border:1px solid #ddd;padding:5px 8px;text-align:center}} .ok{{color:#178a3a}}
</style></head><body><h1>Đường Tăng 4.0</h1><p>Cập nhật {dt.datetime.now():%H:%M %d/%m/%Y}.{note}</p>
<div class="todo"><h3>Cần bạn làm</h3>{ul(todo, "Không có gì.")}</div><h2>Phòng ban</h2><div class="cards">{cards}</div>
<h2>Bảng việc</h2><table><tr><th>Tập</th><th>Kịch bản</th><th>Dựng</th><th>Video</th><th>Đã đẩy</th><th>Ngày đăng</th><th>View YouTube</th></tr>{table}</table>
<h2>Lỗi</h2>{ul(errors, "Không có lỗi.")}</body></html>''', encoding='utf-8')
    return OUT


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--open', action='store_true'); ap.add_argument('--offline', action='store_true'); ap.add_argument('--watch', action='store_true', help='tự tạo lại mỗi 60 giây')
    a = ap.parse_args(); f = build(a.offline); print(f)
    if a.open: webbrowser.open(f.as_uri())
    while a.watch: time.sleep(60); build(a.offline)
