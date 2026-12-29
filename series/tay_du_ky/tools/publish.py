"""Đăng các series lên YouTube + Facebook + TikTok (chung kênh "Chuyện Tôi Kể"). Mỗi ngày đúng 1 video: bản đầy đủ rồi lần lượt từng Short.
Series của ngày đó lấy theo series/lich_dang.json (thứ 2..chủ nhật). Chỉ series có "publish": "tu_dong" trong series.json mới được đăng;
series theo lịch hết bài hoặc chưa duyệt thì series khác bù vào. Tiêu đề, mô tả, nhãn... của từng series nằm ở khối "dang" trong series.json.

Luồng: máy bạn `push` (video -> GitHub Release tag tdk-media, ghi publish/manifest.json) -> GitHub Actions chạy `run --one-ep --go` mỗi ngày:
  YouTube : upload resumable, private + publishAt (hẹn giờ công khai)
  Facebook/TikTok : Buffer createPost (customScheduled) với link video trên Release.
Khóa (git bỏ qua): secrets/youtube.json {client_id, client_secret, refresh_token}, secrets/buffer.json {token, channels{tiktok,facebook}{id}},
secrets/github.json {token}. Trên Actions các file này được ghi từ GitHub Secrets (YOUTUBE_JSON, BUFFER_JSON; GITHUB_TOKEN có sẵn).

  python -X utf8 series/tay_du_ky/tools/publish.py plan                    # liệt kê tập/Shorts đã render + trạng thái từng nền tảng
  python -X utf8 series/tay_du_ky/tools/publish.py push                    # tải video đã render lên Release (chạy lại được)
  python -X utf8 series/tay_du_ky/tools/publish.py auth                    # cấp quyền YouTube (mở trình duyệt; CHỌN ĐÚNG KÊNH "Chuyện Tôi Kể")
  python -X utf8 series/tay_du_ky/tools/publish.py run --one-ep [--go]     # không có --go = chạy thử, không gửi gì
"""
import sys, pathlib, json, os, re, time, argparse, datetime as dt
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths, lich
import requests

ROOT = paths.SERIES_DIR.parent.parent
PUB = paths.SERIES_DIR/'publish'; PUB.mkdir(exist_ok=True)      # các tên PUB/STATE/MANIFEST là của series mặc định
STATE = PUB/'state.json'; MANIFEST = PUB/'manifest.json'
HOLD = PUB/'hold.json'; SOCIAL = PUB/'social.json'      # tập bạn giữ lại; trạng thái thật + lượt xem Facebook/TikTok
SEC = ROOT/'secrets'
REPO = 'LeThanhToan8422/VIDEOS_2D_3D'; TAG = 'tdk-media'
EXPECT_CHANNEL = 'Chuyện Tôi Kể'
VN = dt.timezone(dt.timedelta(hours=7))
START_DAY = dt.date(2026, 12, 25)            # ngày đăng tập 1
FULL_AT = (12, 0); SHORT_FIRST = (12, 0); SHORT_STEP = 0  # full và Shorts cùng 12:00; muốn lệch nhau thì đặt SHORT_STEP (phút)
SERIES_ALL = ROOT/'series'; PLAN_FILE = SERIES_ALL/'lich_dang.json'
MAIN = paths.SERIES_DIR.name               # Tây Du Ký: mã bài và tên file trên Release giữ như cũ, không có tiền tố


def jload(p, d=None): return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d
def jsave(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def secret(n): return jload(SEC/f'{n}.json') or sys.exit(f'Chưa có secrets/{n}.json')


# ---------------------------------------------------------------- series
class Series:
    def __init__(self, sid):
        self.id = sid; self.dir = SERIES_ALL/sid; self.pub = self.dir/'publish'
        cfg = jload(self.dir/'series.json', {}); d = cfg.get('dang', {})
        self.ok = cfg.get('publish') == 'tu_dong'
        self.name = cfg.get('name', sid)
        self.tags = d.get('tags', [self.name.lower()])
        self.desc = d.get('desc', '{title}')
        self.caption = d.get('caption', '{title}')
        self.pl_full = d.get('playlist_full', f'{self.name} – Full tập')
        self.pl_short = d.get('playlist_short', f'{self.name} – Shorts')
        self.pl_desc = d.get('playlist_desc', self.name)

    def state(self): return jload(self.pub/'state.json', {})

    def save(self, name, data): self.pub.mkdir(exist_ok=True); jsave(self.pub/name, data)


def series_of(sid=None): return Series(sid or MAIN)
def all_series(): return [Series(f.parent.name) for f in sorted(SERIES_ALL.glob('*/series.json'))]
def week(): return jload(PLAN_FILE, {}).get('days') or [MAIN]*7


# ---------------------------------------------------------------- metadata
def ep_meta(n, se=None):
    """tên + thể loại của tập: từ kịch bản; không có kịch bản trên máy này (vd GitHub) thì lấy bản đã lưu ở publish/meta.json"""
    se = se or series_of()
    META = se.pub/'meta.json'; name = genre = None
    ep = se.dir/'scripts'/f'ep{n:02d}.ep'
    md = next(iter(sorted(se.dir.glob(f'*MUA*/TAP_{n:02d}*.md'))), None)
    if ep.exists():
        m = re.search(r'^TITLE\s+(.+)', ep.read_text(encoding='utf-8'), re.M); name = m.group(1).strip().capitalize() if m else ''; genre = ''
    elif md:
        txt = md.read_text(encoding='utf-8')
        m = re.search(r'TẬP\s*\d+\s*[:–—-]\s*(.+)', txt); name = (m.group(1).strip() if m else '').title()
        g = re.search(r'THỂ LOẠI:\s*(.+)', txt); genre = g.group(1).strip().capitalize() if g else ''
    if name is None:
        x = jload(META, {}).get(str(n)) or {}
        return x.get('name') or f'Tập {n}', x.get('genre', '')
    try:
        m = jload(META, {})
        if se.ok and m.get(str(n)) != {'name': name, 'genre': genre}:
            m[str(n)] = {'name': name, 'genre': genre}; se.save('meta.json', m)
    except OSError: pass
    return name, genre


def items(se=None):
    """danh sách bài đã render của một series, theo thứ tự đăng: mỗi tập = full + các short"""
    se = se or series_of(); man = manifest(se); out = []
    eps = {f.name[:4] for f in (se.dir/'output').glob('ep??_FULL.mp4')} | {m[1] for k in man if (m := re.match(r'output/(ep\d\d)_FULL\.mp4$', k))}
    for ep in sorted(eps):
        n = int(ep[2:]); name, genre = ep_meta(n, se)
        shorts = [f.relative_to(se.dir).as_posix() for f in sorted((se.dir/'output'/'shorts').glob(f'{ep}_short_*.mp4'))]
        if not shorts: shorts = [k for k in sorted(man) if f'/shorts/{ep}_short_' in k]
        base = f'{se.name} - Tập {n}: {name}'
        hook = jload(se.pub/'titles.json', {}).get(ep)      # tiêu đề câu khách do họp hằng ngày đặt
        desc = se.desc.format(title=base, genre=genre)
        out.append(dict(id=f'{ep}-full', series=se.id, ep=ep, n=n, kind='long', file=f'output/{ep}_FULL.mp4', title=(f'{hook} | {se.name} T{n}' if hook else base)[:100], description=desc, tags=se.tags))
        for k, rel in enumerate(shorts, 1):
            out.append(dict(id=f'{ep}-s{k}', series=se.id, ep=ep, n=n, kind='short', k=k, file=rel, title=(f'{hook} | {se.name} T{n} (phần {k}) #Shorts' if hook else f'{se.name} T{n}: {name} (phần {k}) #Shorts')[:100],
                            description=f'{desc}\n\n#Shorts', tags=se.tags+['shorts']))
    return out


def when(it, day):
    h, m = FULL_AT if it['kind'] == 'long' else divmod(SHORT_FIRST[0]*60 + SHORT_FIRST[1] + SHORT_STEP*(it['k']-1), 60)
    return dt.datetime(day.year, day.month, day.day, h, m, tzinfo=VN)


# ---------------------------------------------------------------- media (GitHub Release)
def manifest(se=None): return jload((se or series_of()).pub/'manifest.json', {})


def asset_name(rel, se=None):
    """mọi series dùng chung một Release: series khác Tây Du Ký thêm tiền tố để ep01 không đè nhau"""
    sid = se.id if se else MAIN
    return ('' if sid == MAIN else sid + '__') + rel.replace('\\', '/').replace('/', '__')


def asset_url(rel, se=None): return f'https://github.com/{REPO}/releases/download/{TAG}/{asset_name(rel, se)}'
def local(rel, se=None): return (se or series_of()).dir/rel


def gh(method, url, **kw):
    h = {'Authorization': 'Bearer ' + secret('github')['token'], 'Accept': 'application/vnd.github+json'}; h.update(kw.pop('headers', {}))
    return requests.request(method, url, headers=h, timeout=kw.pop('timeout', 120), **kw)


def release():
    r = gh('GET', f'https://api.github.com/repos/{REPO}/releases/tags/{TAG}')
    if r.status_code != 200:
        r = gh('POST', f'https://api.github.com/repos/{REPO}/releases', json={'tag_name': TAG, 'name': 'TDK media', 'prerelease': True, 'body': 'Video Tây Du Ký cho GitHub Actions đăng bài.'}); r.raise_for_status()
    j = r.json(); return j['id'], j['upload_url'].split('{')[0]


def cmd_push(a):
    se = series_of(a.series)
    if not se.ok: sys.exit(f'Series "{se.name}" chưa được duyệt để đăng (series.json: "publish" chưa là "tu_dong"). Không tải video lên Release công khai.')
    man = manifest(se); rid, up = release(); have = {}; pg = 1
    while True:
        page = gh('GET', f'https://api.github.com/repos/{REPO}/releases/{rid}/assets?per_page=100&page={pg}').json()
        if not page: break
        have.update({x['name']: x for x in page}); pg += 1
    for it in items(se):
        if a.ep and it['ep'] not in a.ep: continue
        f = local(it['file'], se)
        if not f.exists(): continue
        name = asset_name(it['file'], se); size = f.stat().st_size; x = have.get(name)
        if x and x['size'] == size and x.get('state') == 'uploaded': man[it['file']] = size; continue      # 'starter' = lần trước tải đứt giữa chừng
        print(f'tải lên {it["file"]} ({size/1e6:.0f} MB)')
        if a.dry: continue
        if x: gh('DELETE', f"https://api.github.com/repos/{REPO}/releases/assets/{x['id']}")
        with open(f, 'rb') as fh:
            r = gh('POST', f'{up}?name={name}', data=fh, headers={'Content-Type': 'video/mp4'}, timeout=3600)
        r.raise_for_status()
        if r.json().get('state') != 'uploaded': raise RuntimeError(f'{it["file"]}: GitHub chưa nhận đủ file')
        man[it['file']] = size; se.save('manifest.json', man)
    if a.dry: print('(chạy thử, không ghi gì)'); return
    se.save('manifest.json', man); print('xong; manifest:', len(man), 'file')
    if se.id != MAIN: print(f'Nhớ commit series/{se.id}/publish lên GitHub thì máy đăng mới thấy.')


def ensure(rel, se=None):
    f = local(rel, se)
    if f.exists(): return f
    if rel not in manifest(se): return None
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix('.part')
    with requests.get(asset_url(rel, se), stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(tmp, 'wb') as fh:
            for ch in r.iter_content(1 << 20): fh.write(ch)
    tmp.replace(f); return f


# ---------------------------------------------------------------- YouTube
def yt_token():
    s = secret('youtube')
    r = requests.post('https://oauth2.googleapis.com/token', data={'client_id': s['client_id'], 'client_secret': s['client_secret'],
                      'refresh_token': s['refresh_token'], 'grant_type': 'refresh_token'}, timeout=60); r.raise_for_status(); return r.json()['access_token']


def yt_check(tok):
    """dung neu token khong tro toi kenh mong doi"""
    r = requests.get('https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true', headers={'Authorization': 'Bearer ' + tok}, timeout=60).json()
    name = r['items'][0]['snippet']['title']
    if EXPECT_CHANNEL.lower() not in name.lower(): sys.exit(f'SAI KÊNH: token trỏ tới "{name}", cần "{EXPECT_CHANNEL}". Dừng.')
    print('Kênh YouTube:', name)


def yt_sync_playlists(tok, st, se):
    """Tạo (nếu chưa có) 2 danh sách phát của series và thêm mọi video đã đăng chưa có trong danh sách (full / Shorts). Chạy lại nhiều lần vẫn an toàn."""
    H = {'Authorization': 'Bearer ' + tok}; API = 'https://www.googleapis.com/youtube/v3/'
    mine = {}; pt = ''
    while True:
        r = requests.get(API + 'playlists?part=snippet&mine=true&maxResults=50' + pt, headers=H, timeout=60).json()
        for x in r.get('items', []): mine[x['snippet']['title']] = x['id']
        if not r.get('nextPageToken'): break
        pt = '&pageToken=' + r['nextPageToken']
    for title, want_short in ((se.pl_full, False), (se.pl_short, True)):
        pl = mine.get(title)
        if not pl:
            r = requests.post(API + 'playlists?part=snippet,status', headers=H, timeout=60, json={'snippet': {'title': title, 'defaultLanguage': 'vi',
                              'description': se.pl_desc}, 'status': {'privacyStatus': 'public'}})
            r.raise_for_status(); pl = r.json()['id']; print('Tạo danh sách:', pl)
        have = set(); pt = ''
        while True:
            r = requests.get(API + f'playlistItems?part=snippet&maxResults=50&playlistId={pl}' + pt, headers=H, timeout=60).json()
            have |= {x['snippet']['resourceId']['videoId'] for x in r.get('items', [])}
            if not r.get('nextPageToken'): break
            pt = '&pageToken=' + r['nextPageToken']
        def key(k):
            m = re.match(r'ep(\d+)-(full|s(\d+))', k); return (int(m.group(1)), int(m.group(3) or 0)) if m else (999, 0)
        for k in sorted((k for k in st if re.match(r'ep\d+-(full|s\d+)$', k)), key=key):
            vid = st[k].get('youtube', {}).get('id')
            if not vid or st[k]['youtube'].get('state') != 'uploaded' or k.endswith('-full') == want_short or vid in have: continue
            r = requests.post(API + 'playlistItems?part=snippet', headers=H, timeout=60, json={'snippet': {'playlistId': pl, 'resourceId': {'kind': 'youtube#video', 'videoId': vid}}})
            print('  +', k, 'vào', title[-10:], r.status_code); have.add(vid)


def yt_find(tok, title):
    H = {'Authorization': 'Bearer ' + tok}
    up = requests.get('https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true', headers=H, timeout=60).json()['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    pt = ''
    while True:
        r = requests.get(f'https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&maxResults=50&playlistId={up}{pt}', headers=H, timeout=60).json()
        for i in r.get('items', []):
            if i['snippet']['title'] == title: return i['snippet']['resourceId']['videoId']
        if not r.get('nextPageToken'): return None
        pt = '&pageToken=' + r['nextPageToken']


def up_youtube(it, due, f, tok):
    ex = yt_find(tok, it['title'])
    if ex: return {'state': 'uploaded', 'id': ex, 'note': 'đã có trên kênh'}
    body = {'snippet': {'title': it['title'], 'description': it['description'], 'tags': it['tags'], 'categoryId': '24', 'defaultLanguage': 'vi', 'defaultAudioLanguage': 'vi'},
            'status': {'privacyStatus': 'private', 'publishAt': due.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'),
                       'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': True}}
    size = f.stat().st_size
    r = requests.post('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',
                      headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(size)},
                      data=json.dumps(body, ensure_ascii=False).encode('utf-8'), timeout=120); r.raise_for_status()
    with open(f, 'rb') as fh:
        r = requests.put(r.headers['Location'], data=fh, headers={'Content-Type': 'video/mp4', 'Content-Length': str(size)}, timeout=3600)
    r.raise_for_status(); vid = r.json()['id']
    return {'state': 'uploaded', 'id': vid, 'thumb': yt_thumb(tok, vid, it['id'], series_of(it['series']))}


def yt_thumb(tok, vid, item_id, se=None):
    """đặt thumbnail riêng (publish/thumbs/<id>.jpg, tạo bằng thumbs.py); lỗi thì bỏ qua, video vẫn đăng bình thường"""
    f = (se or series_of()).pub/'thumbs'/f'{item_id}.jpg'
    if not f.exists(): return 'không có ảnh'
    try:
        r = requests.post(f'https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}', data=f.read_bytes(),
                          headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'image/jpeg'}, timeout=120); r.raise_for_status(); return 'ok'
    except Exception as e:  # noqa
        return 'lỗi: ' + str(e)[:150]


def cmd_thumbs(a):
    """đặt thumbnail cho các video đã tải lên YouTube (vd ep01 chạy trước khi có tính năng này)"""
    se = series_of(a.series); st = se.state(); tok = yt_token()
    for it in items(se):
        y = st.get(it['id'], {}).get('youtube', {})
        if y.get('id') and (not a.ep or it['ep'] in a.ep):
            y['thumb'] = yt_thumb(tok, y['id'], it['id'], se); print(it['id'], y['thumb'])
    se.save('state.json', st)


def cmd_auth(a):
    import http.server, urllib.parse, webbrowser
    s = secret('youtube'); got = {}
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            got.update({k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()})
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers(); self.wfile.write('Xong, quay lại cửa sổ lệnh.'.encode())
        def log_message(self, *x): pass
    srv = http.server.HTTPServer(('127.0.0.1', 8765), H)
    url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode({'client_id': s['client_id'], 'redirect_uri': 'http://127.0.0.1:8765', 'response_type': 'code',
          'access_type': 'offline', 'prompt': 'consent', 'scope': 'https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/yt-analytics.readonly'})
    print(f'Mở trình duyệt; CHỌN ĐÚNG KÊNH "{EXPECT_CHANNEL}".'); webbrowser.open(url)
    while 'code' not in got and 'error' not in got: srv.handle_request()
    if 'error' in got: raise SystemExit('Google trả lỗi: ' + got['error'])
    r = requests.post('https://oauth2.googleapis.com/token', data={'code': got['code'], 'client_id': s['client_id'], 'client_secret': s['client_secret'],
                      'redirect_uri': 'http://127.0.0.1:8765', 'grant_type': 'authorization_code'}, timeout=60); r.raise_for_status()
    j = r.json(); yt_check(j['access_token'])   # sai kenh thi dung TRUOC khi ghi de token dang dung
    s['refresh_token'] = j['refresh_token']; jsave(SEC/'youtube.json', s); print('Đã lưu refresh_token.')


# ---------------------------------------------------------------- Buffer
MUT = '''mutation($i: CreatePostInput!){ createPost(input:$i){ __typename
  ... on PostActionSuccess { post { id status dueAt } }
  ... on MutationError { message } } }'''


def gql(q, v=None):
    r = requests.post('https://api.buffer.com', json={'query': q, 'variables': v or {}}, headers={'Authorization': 'Bearer ' + secret('buffer')['token']}, timeout=60)
    r.raise_for_status(); d = r.json()
    if d.get('errors'): raise RuntimeError(json.dumps(d['errors'], ensure_ascii=False)[:400])
    return d['data']


def caption(it):
    return series_of(it['series']).caption.format(title=it['title'].replace(' #Shorts', ''))


def up_buffer(it, plat, due):
    ch = secret('buffer')['channels'][plat]['id']; se = series_of(it['series'])
    v = {'channelId': ch, 'text': caption(it), 'assets': [{'video': {'url': asset_url(it['file'], se) + '?v=' + str(manifest(se).get(it['file'], 0)), 'metadata': {'thumbnailOffset': 100}}}], 'mode': 'customScheduled',
         'dueAt': due.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'), 'schedulingType': 'automatic', 'needsApproval': False, 'aiAssisted': True,
         'metadata': ({'tiktok': {'title': it['title'].replace(' #Shorts', '')[:90], 'isAiGenerated': True}} if plat == 'tiktok'
                      else {'facebook': {'type': 'post' if it['kind'] == 'long' else 'reel'}})}
    r = gql(MUT, {'i': v})['createPost']
    if r['__typename'] != 'PostActionSuccess': raise RuntimeError(r.get('message'))
    return {'state': 'queued', 'id': r['post']['id'], 'dueAt': r['post']['dueAt']}


# ---------------------------------------------------------------- điều phối
# Mỗi ngày đúng 1 video: bản đầy đủ, rồi các ngày sau mỗi ngày 1 Short, hết tập mới sang tập kế.
# Ngày của từng bài ghi ở st[id]['day']; st['days'][ep] = ngày đầu tiên của tập (ep01-07 cũ: cả tập chung một ngày).
AHEAD = 2                                    # chỉ hẹn trước tối đa chừng này ngày (Buffer giới hạn số bài hẹn sẵn)


def last_day(st):
    ds = list(st.get('days', {}).values()) + [v['day'] for k, v in st.items() if k != 'days' and v.get('day')]
    return dt.date.fromisoformat(max(ds)) if ds else None


def first_free(it):
    """ngày sớm nhất còn kịp hẹn giờ cho bài này (không hẹn vào quá khứ)"""
    soon = dt.datetime.now(VN) + dt.timedelta(hours=1); d = max(START_DAY, soon.date())
    return d if when(it, d) >= soon else d + dt.timedelta(days=1)


def booked_day(st, it):
    """ngày đã hẹn cho bài này (bài đang đăng lại vì lỗi), bài mới thì None"""
    s = st.get(it['id'], {})
    return s.get('day') or (st.get('days', {}).get(it['ep']) if s else None)


def pending(st, plats, se):
    held = jload(se.pub/'hold.json', {}); man = manifest(se)
    todo = [it for it in items(se) if it['ep'] not in held and any(st.get(it['id'], {}).get(p, {}).get('state') not in ('uploaded', 'queued') for p in plats)
            and (local(it['file'], se).exists() or it['file'] in man)]
    return sorted(todo, key=order)


def order(it): return (it['n'], it['kind'] != 'long', it.get('k', 0))


def cmd_plan(a):
    for se in all_series():
        st = se.state(); man = manifest(se); its = items(se)
        print(f"== {se.name} ({'được tự đăng' if se.ok else 'CHƯA duyệt, không đăng'}), {len(its)} bài")
        for it in its:
            s = st.get(it['id'], {}); ok = local(it['file'], se).exists(); inm = it['file'] in man
            print(f"{it['id']:10} {it['kind']:5} file={'có' if ok else '-'} release={'có' if inm else '-'}  " + ' '.join(f"{p}={s.get(p, {}).get('state', '-')}" for p in ('youtube', 'facebook', 'tiktok')) + f"  {it['title'][:60]}")


def schedule(states, queues, ok, plats, one_day_ahead):
    """sinh ra (bài, ngày). Bài đăng lại giữ ngày cũ (nếu còn kịp); bài mới lấy lần lượt từng ngày trống, series chọn theo thứ."""
    days = []
    for sid, q in queues.items():
        for it in [i for i in q if booked_day(states[sid], i)]:
            q.remove(it); days.append((it, max(dt.date.fromisoformat(booked_day(states[sid], it)), first_free(it))))
    for it, day in sorted(days, key=lambda x: (x[1], order(x[0]))): yield it, day
    booked = [d for d in [last_day(st) for st in states.values()] + [d for _, d in days] if d]
    last = max(booked, default=None); limit = dt.datetime.now(VN).date() + dt.timedelta(days=AHEAD); w = week()
    while any(queues.values()):
        floor = first_free({'kind': 'long'}); day = max(last + dt.timedelta(days=1), floor) if last else floor
        sid = lich.choose(w, day.weekday(), queues, ok)
        day = max(day, first_free(queues[sid][0]))
        if one_day_ahead and day > limit: return                 # đủ lịch rồi, để lượt sau
        last = day; yield queues[sid].pop(0), day


def cmd_run(a):
    plats = a.platforms; every = {s.id: s for s in all_series()}
    states = {sid: se.state() for sid, se in every.items()}
    ok = [sid for sid, se in every.items() if se.ok]
    queues = {sid: pending(states[sid], plats, every[sid]) for sid in ok}
    def sync(tok):
        for sid, se in every.items():
            if any(k != 'days' for k in states[sid]): yt_sync_playlists(tok, states[sid], se)
    if not any(queues.values()):
        print('Không còn gì để đăng (chưa có tập mới render xong / đã đăng hết).')
        if a.go and 'youtube' in plats: sync(yt_token())
        return
    tok = None; failed = []
    if a.go and 'youtube' in plats: tok = yt_token(); yt_check(tok)
    for it, day in schedule(states, queues, ok, plats, a.one_ep):
        se = every[it['series']]; st = states[se.id]
        due = dt.datetime.fromisoformat(a.at).replace(tzinfo=VN) if a.at else when(it, day)
        s = st.setdefault(it['id'], {}); s['day'] = day.isoformat()
        st.setdefault('days', {}).setdefault(it['ep'], day.isoformat())
        for p in plats:
            if s.get(p, {}).get('state') in ('uploaded', 'queued'): continue
            print(f"{'GỬI' if a.go else 'CHẠY THỬ'} {it['id']:9} -> {p:8} hẹn {due.isoformat(timespec='minutes')}  {it['title'][:50]}")
            if not a.go: continue
            try:
                if p == 'youtube':
                    f = ensure(it['file'], se); s[p] = up_youtube(it, due, f, tok)
                else: s[p] = up_buffer(it, p, due)
                print('   OK', s[p].get('id'))
            except Exception as e:  # noqa
                s[p] = {'state': 'error', 'error': str(e)[:300]}; print('   LỖI:', e); failed.append(f"{se.id}/{it['id']}/{p}")
            se.save('state.json', st)
    if a.go and tok: sync(tok)
    if not a.go: print('\n(chạy thử, chưa gửi gì; thêm --go để gửi thật)')
    if failed: sys.exit(f"ĐĂNG LỖI {len(failed)} bài: {', '.join(failed)}")   # để GitHub báo thất bại và gửi thư


# ---------------------------------------------------------------- kiểm tra bài Facebook/TikTok đã lên thật chưa
POST_FIELDS = '{ status sentAt externalLink error { message } metrics { type value } }'


def cmd_check(a):
    bad = []
    for se in all_series():
        if se.state(): bad += check_one(se)
    if bad: sys.exit('BÀI CHƯA LÊN:\n' + '\n'.join(bad))


def check_one(se):
    st = se.state(); soc = jload(se.pub/'social.json', {}); now = dt.datetime.now(dt.timezone.utc); want = []
    for k, v in st.items():
        if k == 'days': continue
        for p in ('facebook', 'tiktok'):
            e = v.get(p, {})
            if e.get('state') != 'queued' or not e.get('id'): continue
            due = dt.datetime.fromisoformat(e['dueAt'].replace('Z', '+00:00'))
            # hỏi lại: bài chưa xác nhận đã gửi, hoặc còn mới (lượt xem còn đổi)
            if due <= now and (soc.get(k, {}).get(p, {}).get('status') != 'sent' or (now - due).days <= 14): want.append((k, p, e['id'], due))
    new_bad = []
    for i in range(0, len(want), 10):
        batch = want[i:i+10]
        q = 'query{' + ' '.join(f'a{n}: post(input: {{id: {json.dumps(x[2])}}}) {POST_FIELDS}' for n, x in enumerate(batch)) + '}'
        data = gql(q)
        for n, (k, p, pid, due) in enumerate(batch):
            r = data.get(f'a{n}') or {}; m = {x['type']: x['value'] for x in r.get('metrics') or []}
            late = r.get('status') != 'sent' and (now - due).total_seconds() > 6*3600
            bad = (r.get('error') or {}).get('message') or ('quá giờ hẹn mà chưa gửi' if late else '') or ('lỗi' if r.get('status') == 'error' else '')
            if bad and not soc.get(k, {}).get(p, {}).get('bad'): new_bad.append(f'{se.id}/{k}/{p}: {bad}')
            soc.setdefault(k, {})[p] = dict(status=r.get('status'), bad=bad[:200], link=r.get('externalLink'), views=m.get('views') or m.get('impressions') or 0,
                                            reach=m.get('reach') or 0, reactions=m.get('reactions') or 0)
    se.save('social.json', soc); print(f'{se.name}: đã kiểm tra {len(want)} bài Facebook/TikTok'); return new_bad


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('plan'); sp.add_parser('auth'); sp.add_parser('check'); p = sp.add_parser('push'); p.add_argument('--dry', action='store_true'); p.add_argument('--ep', nargs='*', help='chỉ các tập này, vd ep01'); p.add_argument('--series', help='mã series, mặc định tay_du_ky')
    th = sp.add_parser('thumbs'); th.add_argument('--ep', nargs='*'); th.add_argument('--series')
    r = sp.add_parser('run'); r.add_argument('--one-ep', action='store_true'); r.add_argument('--go', action='store_true'); r.add_argument('--at', help='ép giờ đăng (giờ VN), vd 2026-12-24T16:00, cho mọi bài của lượt chạy này'); r.add_argument('--platforms', nargs='+', default=['youtube', 'facebook', 'tiktok'])
    a = ap.parse_args(); {'plan': cmd_plan, 'push': cmd_push, 'auth': cmd_auth, 'run': cmd_run, 'thumbs': cmd_thumbs, 'check': cmd_check}[a.cmd](a)
