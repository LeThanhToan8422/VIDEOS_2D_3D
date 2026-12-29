"""Bảng điều khiển: đọc trạng thái trong repo -> output/dashboard.html (chỉ xem, không gọi AI, không tốn phí).

  python -X utf8 series/tay_du_ky/tools/dashboard.py [--open] [--offline]
"""
import sys, pathlib, re, json, html, argparse, subprocess, datetime as dt, webbrowser, time
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths, renderq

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


def social(fetched):
    """so lieu Facebook/TikTok do GitHub Actions ghi: uu tien ban tren origin (ban o may co the cu)"""
    if fetched:
        r = subprocess.run(['git', '-C', str(ROOT), 'show', f'origin/master:series/{paths.SERIES}/publish/social.json'], capture_output=True, text=True, encoding='utf-8')
        if not r.returncode: return json.loads(r.stdout)
    return jread(PUB/'social.json', {})


def item_key(k):
    m = re.match(r'ep(\d+)-(full|s(\d+))', k); return (int(m[1]), int(m[3] or 0)) if m else (999, 0)


def item_name(k):
    n, i = item_key(k); return f'Tập {n} · ' + (f'short {i}' if i else 'đầy đủ')


def calendar(slot, waiting_ids, today, days_ahead=14):
    """lich 14 ngay: ngay da hen, sau do du kien theo thu tu cac video chua hen; ngay khong co gi = TRONG"""
    by = {}
    for k, d in slot.items():
        if d: by.setdefault(d, []).append((k, False))
    last = max([dt.date.fromisoformat(d) for d in by] or [today - dt.timedelta(days=1)])
    for k in sorted(waiting_ids, key=item_key):
        last = max(last + dt.timedelta(days=1), today); by[last.isoformat()] = [(k, True)]
    out = []
    for i in range(days_ahead):
        d = today + dt.timedelta(days=i); got = sorted(by.get(d.isoformat(), []), key=lambda x: item_key(x[0]))
        if not got: text, cls, label = '–', 'bad', 'Trống'
        else:
            text = item_name(got[0][0]) + (f' + {len(got)-1} short' if len(got) > 1 else '')
            cls, label = ('', 'Dự kiến') if got[0][1] else ('ok', 'Đã hẹn')
        out.append((d, text, cls, label))
    return out


def view_chart(vids, soc):
    """view YouTube theo tap: ban day du so voi tong Short (2 chuoi, mot truc)"""
    eps = sorted({k[:4] for k, v in vids.items() if v['public']})
    data = [(ep, sum(v['views'] for k, v in vids.items() if k == ep+'-full'), sum(v['views'] for k, v in vids.items() if k.startswith(ep+'-s'))) for ep in eps]
    if not data: return ''
    top = max(max(f, s) for _, f, s in data) or 1
    bar = lambda ep, name, n, cls: f'<div class="vbar" title="Tập {int(ep[2:])} · {name}: {n} view"><i class="{cls}" style="width:{n/top*85:.1f}%"></i><span>{n}</span></div>'
    rows = ''.join(f'<div class="vrow"><b>Tập {int(ep[2:])}</b><div>{bar(ep, "bản đầy đủ", f, "s1")}{bar(ep, "các Short", s, "s2")}</div></div>' for ep, f, s in data)
    total = {p: sum(v.get(p, {}).get('views') or 0 for v in soc.values()) for p in ('facebook', 'tiktok')}
    other = (f'Facebook: {total["facebook"]} lượt hiển thị · TikTok: {total["tiktok"]} lượt xem' if soc else 'Facebook và TikTok: chưa có số, sẽ có sau lượt đăng 08:30 kế tiếp')
    return (f'<h2>View YouTube theo tập</h2><div class="card"><div class="legend"><span><i class="s1"></i>Bản đầy đủ</span><span><i class="s2"></i>Tổng các Short</span></div>{rows}'
            f'<p class="mute">{other}</p></div>')


def tail(f):
    try: return f.read_text(encoding='utf-8', errors='replace').strip().splitlines()
    except OSError: return []


CSS = """
:root{--bg:#f4f5f7;--card:#fff;--line:#e4e6eb;--text:#1b1f27;--mute:#6b7280;--accent:#4f46e5;--ok:#15803d;--okbg:#dcfce7;--warn:#a16207;--warnbg:#fef3c7;--bad:#b91c1c;--badbg:#fee2e2;--chip:#eef0f4}
@media (prefers-color-scheme:dark){:root{--bg:#0f1115;--card:#181b22;--line:#2a2f3a;--text:#e8eaf0;--mute:#9aa3b2;--accent:#818cf8;--ok:#4ade80;--okbg:#14351f;--warn:#fbbf24;--warnbg:#3a2d0b;--bad:#f87171;--badbg:#3b1717;--chip:#242936}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 "Segoe UI",system-ui,sans-serif}
main{max-width:1120px;margin:auto;padding:24px 20px 48px} header{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px}
h1{font-size:24px;margin:0} h2{font-size:13px;text-transform:uppercase;letter-spacing:.08em;color:var(--mute);margin:30px 0 10px} a{color:var(--accent);text-decoration:none} .mute{color:var(--mute);font-size:13px}
.grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(190px,1fr))} .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}
.kpi b{display:block;font-size:28px;line-height:1.2;margin:4px 0} .kpi.bad{border-color:var(--bad)} .kpi.bad b{color:var(--bad)}
.alert{border-radius:12px;padding:10px 14px;margin-top:8px;background:var(--warnbg);color:var(--warn)} .alert.bad{background:var(--badbg);color:var(--bad)}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:space-between} form{display:inline;margin:0}
button{font:inherit;padding:7px 14px;border-radius:9px;border:1px solid var(--line);background:var(--card);color:var(--text);cursor:pointer} button:hover{border-color:var(--accent)}
button.primary{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
pre{background:#11141a;color:#d6dae3;border-radius:12px;padding:14px;white-space:pre-wrap;font-size:13px}
.bar{height:8px;background:var(--chip);border-radius:9px;overflow:hidden;margin-top:8px} .bar i{display:block;height:100%;background:var(--accent)}
.tablebox{overflow-x:auto;padding:0} table{width:100%;border-collapse:collapse} th,td{padding:9px 14px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap} th{font-size:12px;color:var(--mute);text-transform:uppercase} tr:last-child td{border:0}
.pill{display:inline-block;padding:2px 10px;border-radius:99px;font-size:13px;background:var(--chip);color:var(--mute)} .pill.ok{background:var(--okbg);color:var(--ok)} .pill.warn{background:var(--warnbg);color:var(--warn)} .pill.run{background:var(--accent);color:#fff}
.s1{background:#2a78d6} .s2{background:#1baf7a} @media (prefers-color-scheme:dark){.s1{background:#3987e5} .s2{background:#199e70}}
.legend{display:flex;gap:16px;font-size:13px;margin-bottom:8px} .legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px}
.vrow{display:grid;grid-template-columns:64px 1fr;align-items:center;gap:10px;margin:10px 0} .vbar{display:flex;align-items:center;gap:8px;margin:2px 0} .vbar i{display:block;height:9px;min-width:2px;border-radius:0 4px 4px 0} .vbar span{font-size:12px;color:var(--mute)}
.pill.bad{background:var(--badbg);color:var(--bad)}
.go{display:inline-block;margin-top:14px;padding:10px 18px;border-radius:10px;background:var(--accent);color:#fff;font-weight:600}
"""

STATE = {}   # so lieu lan build gan nhat, dung cho van phong 3D


def build(offline=False, panel=None, live=None):
    """panel(rows_local_only) -> HTML điều khiển chèn lên đầu trang (control.py)"""
    t0 = time.time(); fetched = not offline and subprocess.run(['git', '-C', str(ROOT), 'fetch', '-q'], capture_output=True, timeout=60).returncode == 0
    net = dict(online=bool(fetched), seconds=round(time.time()-t0, 1)) if not offline else None
    st = remote('state.json', fetched); hist = remote('stats.json', fetched); man = jread(PUB/'manifest.json', {}); local_man = man
    if fetched:    # GitHub Actions chi dang nhung gi co trong manifest TREN GITHUB
        r = subprocess.run(['git', '-C', str(ROOT), 'show', f'origin/master:series/{paths.SERIES}/publish/manifest.json'], capture_output=True, text=True, encoding='utf-8')
        if not r.returncode: man = json.loads(r.stdout)
    waiting = []
    today = dt.date.today(); days = st.get('days', {}); e = html.escape
    day = sorted(hist)[-1] if hist else None; vids = hist[day]['videos'] if day else {}
    rows = []; errors = []; todo = []; rendering = []
    for n in range(1, 21):
        ep = f'ep{n:02d}'
        script = any((SD/'TAY_DU_KY_MUA_1').glob(f'TAP_{n:02d}_*.md'))
        scenes = len(list((paths.EPISODES/ep).glob('scene*/build.py')))
        status = tail(WORK/f'run_{ep}.status.txt'); pushed = f'output/{ep}_FULL.mp4' in man; video = pushed or f'output/{ep}_FULL.mp4' in local_man or (SD/'output'/f'{ep}_FULL.mp4').exists()
        busy = bool(status) and 'KET THUC' not in status[-1]   # FULL co truoc Shorts: chua KET THUC thi chua cho duyet
        if video and not busy and not pushed and ep not in days: waiting.append(ep)
        running = live is None or live.get('render')       # trang thai file con do nhung tien trinh da tat = do dang
        if busy and not pushed: rendering.append((ep, status[-1], not running or time.time()-(WORK/f'run_{ep}.status.txt').stat().st_mtime > 7200))
        if status and not video and 'LOI:' in status[-1]: errors.append(f'{ep}: render lỗi – {status[-1]}')
        posts = {k: v for k, v in st.items() if k.startswith(ep+'-')}
        for k, v in posts.items():
            errors += [f'{k} / {p}: {s.get("error", "")[:120]}' for p, s in v.items() if isinstance(s, dict) and s.get('state') in ('error', 'unknown', 'submitting')]
        views = sum(v['views'] for k, v in vids.items() if k.startswith(ep+'-'))
        when = days.get(ep)
        rows.append((ep, script, f'{scenes} cảnh' if scenes else '–', video, pushed,
                     (f'{when[8:]}/{when[5:7]}' + (' (đã tới ngày)' if when <= today.isoformat() else '')) if when and posts else '–',
                     str(views) if any(k.startswith(ep+'-') for k in vids) else '–'))
    # moi ngay 1 video: lich tinh theo tung bai, kho = ngay cuoi da hen + so video da day len ma chua hen
    slot = {k: v.get('day') or days.get(k[:4]) for k, v in st.items() if k != 'days'}
    ids = [re.sub(r'output/(?:shorts/)?(ep\d+)_(?:(FULL)|short_(\d+))\.mp4', lambda m: f'{m[1]}-full' if m[2] else f'{m[1]}-s{m[3]}', f) for f in man]
    hold = jread(PUB/'hold.json', {}); soc = social(fetched)
    loose = [i for i in ids if not any(st.get(i, {}).get(p, {}).get('state') in ('uploaded', 'queued') for p in PLATS)]
    unsched = sum(1 for i in loose if i[:4] not in hold)
    errors += [f'{k} / {p}: {s["bad"]}' for k, v in soc.items() for p, s in v.items() if s.get('bad')]
    last = max([dt.date.fromisoformat(d) for d in list(days.values()) + [d for d in slot.values() if d]] or [today]); stock = max(last, today) + dt.timedelta(days=unsched)
    left = (stock-today).days
    if left <= 5: todo.append(f'Video đã đẩy lên chỉ đủ đăng đến {stock:%d/%m} (còn {left} ngày). Cần render và đẩy thêm.')
    if not day: todo.append('Chưa có số liệu YouTube: chạy analytics.py collect.')
    elif hist[day]['analytics_error']: todo.append('Chưa lấy được tỉ lệ giữ chân: chạy publish.py auth và bật YouTube Analytics API.')
    if waiting: todo.append(f'Chờ bạn duyệt để đăng: {", ".join(waiting)}.')
    if errors: todo.append(f'Có {len(errors)} lỗi, xem mục Lỗi.')

    pub = [v for v in vids.values() if v['public']]; views_all = sum(v['views'] for v in pub)
    queued = sum(1 for k, v in st.items() if k != 'days' for p in PLATS if v.get(p, {}).get('state') in ('uploaded', 'queued'))
    link = lambda rel, label: f'<a href="../{rel}">{label}</a>' if (SD/rel).exists() else ''
    kpi = lambda title, big, small, bad=False: f'<div class="card kpi{" bad" if bad else ""}"><span class="mute">{title}</span><b>{big}</b><span class="mute">{small}</span></div>'
    kpis = (kpi('Đủ video để đăng', f'{max(left, 0)} ngày', f'đến hết {stock:%d/%m}', left <= 3)
            + kpi('Tập đã ra video', f'{sum(r[3] for r in rows)}/20', f'{sum(r[4] for r in rows)} tập đã lên GitHub')
            + kpi('View YouTube', f'{views_all:,}'.replace(',', '.') if day else '–', f'{len(pub)} video công khai · số liệu {day[8:]}/{day[5:7]}' if day else 'chưa có số liệu')
            + kpi('Bài đã xếp lịch', queued, 'YouTube, Facebook, TikTok'))
    alerts = ''.join(f'<div class="alert{" bad" if errors and "lỗi" in t else ""}">{e(t)}</div>' for t in todo if not t.startswith('Chờ bạn duyệt'))
    pill = lambda cls, text: f'<span class="pill {cls}">{text}</span>'
    def state(ep, video, pushed, when):
        if when and when <= today.isoformat(): return pill('ok', 'Đã đăng')
        if when: return pill('ok', 'Đã lên lịch')
        if pushed: return pill('ok', 'Chờ tới lượt')
        if ep in waiting: return pill('warn', 'Chờ bạn duyệt')
        if rendering and rendering[-1][0] == ep: return pill('warn', 'Dở dang') if rendering[-1][2] else pill('run', 'Đang render')
        return pill('', 'Chưa render')
    def line(r):
        ep, script, scenes, video, pushed, when, views = r; d = days.get(ep) if when != '–' else None
        return f'<tr><td><b>Tập {int(ep[2:])}</b></td><td>{state(ep, video, pushed, d)}</td><td>{f"{d[8:]}/{d[5:7]}" if d else "–"}</td><td>{views}</td></tr>'
    head = '<tr><th>Tập</th><th>Trạng thái</th><th>Ngày đăng</th><th>View</th></tr>'
    active = [r for r in rows if r[3]] + [r for r in rows if not r[3]][:2]; rest = [r for r in rows if r not in active]
    box = lambda rs: f'<div class="card tablebox"><table>{head}{"".join(map(line, rs))}</table></div>'
    board = box(active) + (f'<details><summary class="mute">Xem {len(rest)} tập còn lại</summary>{box(rest)}</details>' if rest else '')
    plan = calendar(slot, [i for i in loose if i[:4] not in hold], today)
    cal = ('<h2>Lịch đăng 14 ngày tới</h2><div class="card tablebox"><table><tr><th>Ngày</th><th>Video</th><th>Trạng thái</th></tr>'
           + ''.join(f'<tr><td>{d:%d/%m}</td><td>{e(t)}</td><td>{pill(c, lb)}</td></tr>' for d, t, c, lb in plan) + '</table></div>'
           + (f'<p class="mute">Chưa tính {", ".join("tập " + str(int(w[2:])) for w in waiting)}: đã render nhưng chưa đẩy lên.</p>' if waiting else ''))
    chart = view_chart(vids, soc)
    live = live or {}
    at = ''
    if rendering:
        now = next((r for r in rendering if r[0] == renderq.current()), rendering[-1])   # dung tap may dang chay, khong phai file trang thai cu
        m = re.search(r'scene(\d+)', now[1]); at = f'tập {int(now[0][2:])}' + (f', cảnh {int(m.group(1))}/8' if m else '')
    # bai da toi ngay dang TRUOC ngay chup so lieu ma van chua cong khai = khong len
    late = sorted(k for k, v in vids.items() if not v['public'] and slot.get(k) and slot[k] < day)
    top = sorted(((v['views'], k, v['video']) for k, v in vids.items() if v['public']), reverse=True)[:5]
    STATE.update(at=at, waiting=list(waiting), views=views_all, days=max(left, 0), errors=errors, late=late, top=top,
                 schedule=sorted(([k, d] for k, d in slot.items() if d and d >= today.isoformat()), key=lambda x: (x[1], x[0])), scripts=sum(r[1] for r in rows), rendered=sum(r[3] for r in rows),
                 calendar=[[d.isoformat(), t, c, lb] for d, t, c, lb in plan], queued=queued, made=sum(r[3] for r in rows), pushed=sum(r[4] for r in rows),
                 chart=[[ep, sum(v['views'] for k, v in vids.items() if k == ep+'-full'), sum(v['views'] for k, v in vids.items() if k.startswith(ep+'-s'))]
                        for ep in sorted({k[:4] for k, v in vids.items() if v['public']})],
                 net=net, publish_queue=sorted({i[:4] for i in loose}),
                 social={p: sum(v.get(p, {}).get('views') or 0 for v in soc.values()) for p in ('facebook', 'tiktok')} if soc else None)
    office = '<a class="go" href="/office3d">🏢 Mở văn phòng 3D</a>'
    note = '' if fetched else ' · Không kết nối được GitHub, đang hiện dữ liệu trên máy'
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="30"><title>Đường Tăng 4.0</title><style>{CSS}</style></head><body><main>'
                   f'<header><h1>Đường Tăng 4.0 · Trung tâm sản xuất</h1><span class="mute">Cập nhật {dt.datetime.now():%H:%M %d/%m}{note}</span></header>'
                   f'{alerts}{office}<h2>Tổng quan</h2><div class="grid">{kpis}</div>{panel(waiting) if panel else ""}'
                   f'{cal}{chart}<h2 id="cactap">Các tập</h2>{board}'
                   + (f'<h2>Lỗi</h2>' + ''.join(f'<div class="alert bad">{e(x)}</div>' for x in errors) if errors else '')
                   + '</main></body></html>', encoding='utf-8')
    return OUT


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--open', action='store_true'); ap.add_argument('--offline', action='store_true'); ap.add_argument('--watch', action='store_true', help='tự tạo lại mỗi 60 giây')
    a = ap.parse_args(); f = build(a.offline); print(f)
    if a.open: webbrowser.open(f.as_uri())
    while a.watch: time.sleep(60); build(a.offline)
