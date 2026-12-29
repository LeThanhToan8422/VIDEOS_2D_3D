"""Lấy số liệu YouTube và viết báo cáo.

  python -X utf8 studio/analytics.py collect    # lấy số liệu (publish/stats.json, retention.json)
  python -X utf8 studio/analytics.py report     # viết publish/reports/<ngày>.md và latest.md
Tỉ lệ giữ chân / thời gian xem cần quyền yt-analytics.readonly (chạy lại `publish.py auth`) và bật "YouTube Analytics API"
trong Google Cloud. Chưa có quyền thì collect vẫn lấy view / like / bình luận.
"""
import sys, pathlib, re, argparse, datetime as dt
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import requests
import publish as P

MIN_VIEWS = 100         # duoi muc nay khong ket luan gi


# ---------------------------------------------------------------- thu thap
def seconds(iso):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or '')
    d, h, mi, s = (int(x or 0) for x in m.groups()); return d*86400+h*3600+mi*60+s


def num(s, key):
    """số YouTube trả về; không trả (đã ẩn) thì None, không phải 0"""
    return int(s[key]) if key in s else None


def videos(st):
    return {v['youtube']['id']: k for k, v in st.items() if k != 'days' and v.get('youtube', {}).get('id')}


def analytics_query(tok, **q):
    today = dt.date.today().isoformat()
    r = requests.get('https://youtubeanalytics.googleapis.com/v2/reports', headers={'Authorization': 'Bearer ' + tok},
                     params={'ids': 'channel==MINE', 'startDate': '2026-01-01', 'endDate': today, **q}, timeout=60)
    if r.status_code != 200: raise RuntimeError(f"{r.status_code} {r.json().get('error', {}).get('message', r.text)[:250]}")
    j = r.json(); cols = [c['name'] for c in j['columnHeaders']]
    return [dict(zip(cols, row)) for row in j.get('rows', [])]


def cmd_collect(a):
    """mọi series đã đăng video: số liệu nằm trong publish/ của series đó"""
    posted = [(se, ids) for se in P.all_series() if (ids := videos(se.state()))]
    if not posted: return print('Chưa series nào có video đã đăng.')
    tok = P.yt_token(); P.yt_check(tok)
    for se, ids in posted: collect(se, ids, tok)


def collect(se, ids, tok):
    vids = list(ids); now = {}
    for i in range(0, len(vids), 50):
        r = requests.get('https://www.googleapis.com/youtube/v3/videos', headers={'Authorization': 'Bearer ' + tok},
                         params={'part': 'statistics,contentDetails,status', 'id': ','.join(vids[i:i+50])}, timeout=60); r.raise_for_status()
        for x in r.json()['items']:
            s = x['statistics']
            now[ids[x['id']]] = dict(video=x['id'], public=x['status']['privacyStatus'] == 'public', length=seconds(x['contentDetails']['duration']),
                                     views=int(s.get('viewCount', 0)), likes=num(s, 'likeCount'), comments=num(s, 'commentCount'))
    note = ''; ret = P.jload(se.pub/'retention.json', {})
    pub = [v['video'] for v in now.values() if v['public']]
    try:
        for i in range(0, len(pub), 200):
            for row in analytics_query(tok, dimensions='video', filters='video==' + ','.join(pub[i:i+200]), sort='-views', maxResults=200,
                                       metrics='views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,shares'):
                now[ids[row.pop('video')]]['analytics'] = row
        for k, v in now.items():
            if not v['public']: continue
            rows = analytics_query(tok, dimensions='elapsedVideoTimeRatio', metrics='audienceWatchRatio,relativeRetentionPerformance', filters='video==' + v['video'])
            if rows: ret[k] = [[x['elapsedVideoTimeRatio'], x['audienceWatchRatio'], x.get('relativeRetentionPerformance')] for x in rows]
    except RuntimeError as e:
        note = str(e); print('Không lấy được YouTube Analytics:', note)
    hist = P.jload(se.pub/'stats.json', {}); hist[dt.datetime.now(P.VN).date().isoformat()] = {'videos': now, 'analytics_error': note}
    se.save('stats.json', hist); se.save('retention.json', ret)
    print(f'{se.name}: {len(now)} video ({len(pub)} đã công khai), {len(ret)} video có đường giữ chân')


# ---------------------------------------------------------------- bao cao
def mmss(t): return f'{int(t)//60}:{int(t) % 60:02d}'


def drops(curve, length, top=3):
    """cac doan 5% video mat nhieu nguoi xem nhat (bo 5% dau - tinh rieng)"""
    step = max(1, len(curve)//20); out = []
    for i in range(step, len(curve)-step, step):
        d = curve[i][1]-curve[i+step][1]
        if d > 0.02: out.append((d, curve[i][0]*length, curve[i+step][0]*length))
    return sorted(out, reverse=True)[:top]


def cmd_report(a):
    have = [se for se in P.all_series() if P.jload(se.pub/'stats.json')]
    if not have: return print('Chưa có số liệu, chạy collect trước.')
    for se in have: report(se)


def report(se):
    hist = P.jload(se.pub/'stats.json')
    days = sorted(hist); today = days[-1]; cur = hist[today]['videos']; ret = P.jload(se.pub/'retention.json', {})
    old = [d for d in days if d <= (dt.date.fromisoformat(today)-dt.timedelta(days=7)).isoformat()]
    prev = hist[old[-1]]['videos'] if old else {}
    pub = {k: v for k, v in cur.items() if v['public']}
    order = lambda k: (int(k[2:4]), 0 if k.endswith('full') else int(k.split('-s')[1]))
    L = [f'# Báo cáo YouTube ngày {today}: {se.name}', '']
    tot = sum(v['views'] for v in pub.values())
    L.append(f'{len(pub)} video công khai, {tot} view, {sum(v["likes"] or 0 for v in pub.values())} like, {sum(v["comments"] or 0 for v in pub.values())} bình luận.'
             + (f' Tăng {tot-sum(v["views"] for v in prev.values() if v["public"])} view so với {old[-1]}.' if old else ''))
    if hist[today]['analytics_error']: L += ['', f'**Chưa có thời gian xem và tỉ lệ giữ chân:** {hist[today]["analytics_error"]}']
    if tot < MIN_VIEWS*max(1, len(pub)): L += ['', f'**Ít dữ liệu:** trung bình dưới {MIN_VIEWS} view mỗi video, so sánh bên dưới chỉ để tham khảo.']
    L += ['', '| Video | View | +7 ngày | Like | Bình luận | Xem trung bình | % đã xem |', '|---|---|---|---|---|---|---|']
    for k in sorted(pub, key=order):
        v = pub[k]; an = v.get('analytics', {})
        L.append(f"| [{k}](https://youtu.be/{v['video']}) | {v['views']} | {v['views']-prev[k]['views'] if k in prev else '–'} | {'–' if v['likes'] is None else v['likes']} | {'–' if v['comments'] is None else v['comments']} | "
                 f"{mmss(an['averageViewDuration']) if an else '–'} | {str(round(an['averageViewPercentage']))+'%' if an else '–'} |")
    L += ['', '## Full so với Shorts', '']
    for name, group in (('Full', [v for k, v in pub.items() if k.endswith('full')]), ('Shorts', [v for k, v in pub.items() if not k.endswith('full')])):
        if not group: continue
        pct = [v['analytics']['averageViewPercentage'] for v in group if v.get('analytics')]
        L.append(f'- {name}: {len(group)} video, trung bình {sum(v["views"] for v in group)/len(group):.0f} view' + (f', xem {sum(pct)/len(pct):.0f}% video' if pct else ''))
    L += ['', '## Chỗ người xem thoát', '']
    shown = 0
    for k in sorted(ret, key=order):
        if k not in pub or not ret[k]: continue
        shown += 1; v = pub[k]; c = ret[k]; length = v['length']
        low = ' (ít view, chưa đáng tin)' if v['views'] < MIN_VIEWS else ''
        hook = min(c, key=lambda x: abs(x[0]*length-30))[1]
        L += [f'### {k}: {v["views"]} view{low}', f'- Còn lại ở giây 30: {hook:.0%}']
        for d, t0, t1 in drops(c, length):
            L.append(f'- Mất {d:.0%} trong khoảng {mmss(t0)}–{mmss(t1)}')
        L.append('')
    if not shown: L.append('Chưa có dữ liệu giữ chân (chưa cấp quyền, hoặc YouTube chưa đủ view để trả về; số liệu thường trễ 2–3 ngày).')
    L += ['', 'Báo cáo này chỉ nêu số và vị trí. Nguyên nhân cần xem lại đúng đoạn video đó rồi mới kết luận.']
    reports = se.pub/'reports'; reports.mkdir(exist_ok=True); txt = '\n'.join(L)+'\n'
    for f in (reports/f'{today}.md', reports/'latest.md'): f.write_text(txt, encoding='utf-8')
    print(txt)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('collect'); sp.add_parser('report')
    a = ap.parse_args(); {'collect': cmd_collect, 'report': cmd_report}[a.cmd](a)
