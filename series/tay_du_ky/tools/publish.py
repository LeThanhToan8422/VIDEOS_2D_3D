"""Đăng "Tây Du Ký: Đường Tăng 4.0" lên YouTube + Facebook + TikTok (kênh "Chuyện Tôi Kể"). Mỗi ngày đúng 1 video: bản đầy đủ rồi lần lượt từng Short.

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
import paths
import requests

ROOT = paths.SERIES_DIR.parent.parent
OUT = paths.SERIES_DIR/'output'
SCRIPTS = paths.SERIES_DIR/'TAY_DU_KY_MUA_1'
PUB = paths.SERIES_DIR/'publish'; PUB.mkdir(exist_ok=True)
STATE = PUB/'state.json'; MANIFEST = PUB/'manifest.json'
HOLD = PUB/'hold.json'; SOCIAL = PUB/'social.json'      # tập bạn giữ lại; trạng thái thật + lượt xem Facebook/TikTok
SEC = ROOT/'secrets'
REPO = 'LeThanhToan8422/VIDEOS_2D_3D'; TAG = 'tdk-media'
EXPECT_CHANNEL = 'Chuyện Tôi Kể'
VN = dt.timezone(dt.timedelta(hours=7))
START_DAY = dt.date(2026, 12, 25)            # ngày đăng tập 1
FULL_AT = (12, 0); SHORT_FIRST = (12, 0); SHORT_STEP = 0  # full và Shorts cùng 12:00; muốn lệch nhau thì đặt SHORT_STEP (phút)
SERIES = 'Tây Du Ký: Đường Tăng 4.0'
TAGS = ['tây du ký', 'đường tăng 4.0', 'hài', 'phim hoạt hình', 'xuyên không', 'isekai', 'chibi']


def jload(p, d=None): return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d
def jsave(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def secret(n): return jload(SEC/f'{n}.json') or sys.exit(f'Chưa có secrets/{n}.json')


# ---------------------------------------------------------------- metadata
def ep_meta(n):
    f = next(iter(sorted(SCRIPTS.glob(f'TAP_{n:02d}_*.md'))), None)
    META = PUB/'meta.json'
    if not f:
        m = json.loads(META.read_text(encoding='utf-8')) if META.exists() else {}
        x = m.get(str(n)) or {}
        return x.get('name') or f'Tập {n}', x.get('genre', '')
    txt = f.read_text(encoding='utf-8')
    m = re.search(r'TẬP\s*\d+\s*[:–—-]\s*(.+)', txt); name = (m.group(1).strip() if m else '').title()
    g = re.search(r'THỂ LOẠI:\s*(.+)', txt); genre = g.group(1).strip().capitalize() if g else ''
    try:
        m = json.loads(META.read_text(encoding='utf-8')) if META.exists() else {}
        m[str(n)] = {'name': name, 'genre': genre}; PUB.mkdir(exist_ok=True); META.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding='utf-8')
    except OSError: pass
    return name, genre


def items():
    """danh sách bài đã render, theo thứ tự đăng: mỗi tập = full + các short"""
    out = []
    for n in range(1, 21):
        ep = f'ep{n:02d}'; name, genre = ep_meta(n); full = OUT/f'{ep}_FULL.mp4'
        shorts = sorted((OUT/'shorts').glob(f'{ep}_short_*.mp4'))
        if not full.exists() and f'output/{ep}_FULL.mp4' not in manifest(): continue
        if not shorts: shorts = [pathlib.Path(k) for k in sorted(manifest()) if f'/shorts/{ep}_short_' in k]
        base = f'{SERIES} - Tập {n}: {name}'
        desc = (f'{SERIES} - Tập {n}: {name}\n{genre}.\n\nHài 2D chibi: Lê Minh - kỹ sư phần mềm - xuyên không vào thân xác Đường Tăng, '
                f'kèm hệ thống WESTWARD "bựa" và một đội thỉnh kinh không ai bình thường.\n\n#tâydukỳ #đườngtăng40 #hài #hoạthình')
        out.append(dict(id=f'{ep}-full', ep=ep, n=n, kind='long', file=f'output/{ep}_FULL.mp4', title=base[:100], description=desc, tags=TAGS))
        for k, s in enumerate(shorts, 1):
            rel = s.as_posix().split('series/tay_du_ky/')[-1] if 'series/tay_du_ky/' in s.as_posix() else s.as_posix()
            out.append(dict(id=f'{ep}-s{k}', ep=ep, n=n, kind='short', k=k, file=rel, title=f'{SERIES} T{n}: {name} (phần {k}) #Shorts'[:100],
                            description=f'{desc}\n\n#Shorts', tags=TAGS+['shorts']))
    return out


def when(it, day):
    h, m = FULL_AT if it['kind'] == 'long' else divmod(SHORT_FIRST[0]*60 + SHORT_FIRST[1] + SHORT_STEP*(it['k']-1), 60)
    return dt.datetime(day.year, day.month, day.day, h, m, tzinfo=VN)


# ---------------------------------------------------------------- media (GitHub Release)
def manifest(): return jload(MANIFEST, {})
def asset_name(rel): return rel.replace('\\', '/').replace('/', '__')
def asset_url(rel): return f'https://github.com/{REPO}/releases/download/{TAG}/{asset_name(rel)}'
def local(rel): return paths.SERIES_DIR/rel


def gh(method, url, **kw):
    h = {'Authorization': 'Bearer ' + secret('github')['token'], 'Accept': 'application/vnd.github+json'}; h.update(kw.pop('headers', {}))
    return requests.request(method, url, headers=h, timeout=kw.pop('timeout', 120), **kw)


def release():
    r = gh('GET', f'https://api.github.com/repos/{REPO}/releases/tags/{TAG}')
    if r.status_code != 200:
        r = gh('POST', f'https://api.github.com/repos/{REPO}/releases', json={'tag_name': TAG, 'name': 'TDK media', 'prerelease': True, 'body': 'Video Tây Du Ký cho GitHub Actions đăng bài.'}); r.raise_for_status()
    j = r.json(); return j['id'], j['upload_url'].split('{')[0]


def cmd_push(a):
    man = manifest(); rid, up = release(); have = {}; pg = 1
    while True:
        page = gh('GET', f'https://api.github.com/repos/{REPO}/releases/{rid}/assets?per_page=100&page={pg}').json()
        if not page: break
        have.update({x['name']: x for x in page}); pg += 1
    for it in items():
        if a.ep and it['ep'] not in a.ep: continue
        f = local(it['file'])
        if not f.exists(): continue
        name = asset_name(it['file']); size = f.stat().st_size; x = have.get(name)
        if x and x['size'] == size: man[it['file']] = size; continue
        if x: gh('DELETE', f"https://api.github.com/repos/{REPO}/releases/assets/{x['id']}")
        print(f'tải lên {it["file"]} ({size/1e6:.0f} MB)')
        if a.dry: continue
        with open(f, 'rb') as fh:
            r = gh('POST', f'{up}?name={name}', data=fh, headers={'Content-Type': 'video/mp4'}, timeout=3600)
        r.raise_for_status(); man[it['file']] = size; jsave(MANIFEST, man)
    jsave(MANIFEST, man); print('xong; manifest:', len(man), 'file')


def ensure(rel):
    f = local(rel)
    if f.exists(): return f
    if rel not in manifest(): return None
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix('.part')
    with requests.get(asset_url(rel), stream=True, timeout=120) as r:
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


PL_FULL = 'Tây Du Ký: Đường Tăng 4.0 – Full tập'
PL_SHORTS = 'Tây Du Ký: Đường Tăng 4.0 – Shorts'


def yt_sync_playlists(tok, st):
    """Tạo (nếu chưa có) 2 danh sách phát và thêm mọi video đã đăng chưa có trong danh sách (full / Shorts). Chạy lại nhiều lần vẫn an toàn."""
    H = {'Authorization': 'Bearer ' + tok}; API = 'https://www.googleapis.com/youtube/v3/'
    mine = {}; pt = ''
    while True:
        r = requests.get(API + 'playlists?part=snippet&mine=true&maxResults=50' + pt, headers=H, timeout=60).json()
        for x in r.get('items', []): mine[x['snippet']['title']] = x['id']
        if not r.get('nextPageToken'): break
        pt = '&pageToken=' + r['nextPageToken']
    for title, want_short in ((PL_FULL, False), (PL_SHORTS, True)):
        pl = mine.get(title)
        if not pl:
            r = requests.post(API + 'playlists?part=snippet,status', headers=H, timeout=60, json={'snippet': {'title': title, 'defaultLanguage': 'vi',
                              'description': 'Series hài 2D: Tây Du Ký phiên bản Đường Tăng 4.0.'}, 'status': {'privacyStatus': 'public'}})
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
    return {'state': 'uploaded', 'id': vid, 'thumb': yt_thumb(tok, vid, it['id'])}


def yt_thumb(tok, vid, item_id):
    """đặt thumbnail riêng (publish/thumbs/<id>.jpg, tạo bằng thumbs.py); lỗi thì bỏ qua, video vẫn đăng bình thường"""
    f = PUB/'thumbs'/f'{item_id}.jpg'
    if not f.exists(): return 'không có ảnh'
    try:
        r = requests.post(f'https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}', data=f.read_bytes(),
                          headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'image/jpeg'}, timeout=120); r.raise_for_status(); return 'ok'
    except Exception as e:  # noqa
        return 'lỗi: ' + str(e)[:150]


def cmd_thumbs(a):
    """đặt thumbnail cho các video đã tải lên YouTube (vd ep01 chạy trước khi có tính năng này)"""
    st = jload(STATE, {}); tok = yt_token()
    for it in items():
        y = st.get(it['id'], {}).get('youtube', {})
        if y.get('id') and (not a.ep or it['ep'] in a.ep):
            y['thumb'] = yt_thumb(tok, y['id'], it['id']); print(it['id'], y['thumb'])
    jsave(STATE, st)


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
    base = it['title'].replace(' #Shorts', '')
    return f"{base}\n\n{SERIES} - hài 2D chibi, xuyên không vào thân xác Đường Tăng.\n#tâydukỳ #hài #hoạthình #xuyênkhông #fyp"


def up_buffer(it, plat, due):
    ch = secret('buffer')['channels'][plat]['id']
    v = {'channelId': ch, 'text': caption(it), 'assets': [{'video': {'url': asset_url(it['file']) + '?v=' + str(manifest().get(it['file'], 0)), 'metadata': {'thumbnailOffset': 100}}}], 'mode': 'customScheduled',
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


def item_day(st, it):
    """ngày dành cho bài: bài đã có ngày (đang đăng lại vì lỗi) giữ ngày cũ nếu còn kịp; bài mới lấy ngày trống kế tiếp"""
    s = st.get(it['id'], {}); floor = first_free(it)
    old = s.get('day') or (st.get('days', {}).get(it['ep']) if s else None)
    if old: return max(dt.date.fromisoformat(old), floor), False
    last = last_day(st)
    return (max(last + dt.timedelta(days=1), floor) if last else floor), True


def pending(st, plats):
    held = jload(HOLD, {})
    return [it for it in items() if it['ep'] not in held and any(st.get(it['id'], {}).get(p, {}).get('state') not in ('uploaded', 'queued') for p in plats)
            and (local(it['file']).exists() or it['file'] in manifest())]


def cmd_plan(a):
    st = jload(STATE, {})
    for it in items():
        s = st.get(it['id'], {}); ok = local(it['file']).exists(); inm = it['file'] in manifest()
        print(f"{it['id']:10} {it['kind']:5} file={'có' if ok else '-'} release={'có' if inm else '-'}  " + ' '.join(f"{p}={s.get(p, {}).get('state', '-')}" for p in ('youtube', 'facebook', 'tiktok')) + f"  {it['title'][:60]}")


def cmd_run(a):
    plats = a.platforms; st = jload(STATE, {}); todo = pending(st, plats)
    if not todo:
        print('Không còn gì để đăng (chưa có tập mới render xong / đã đăng hết).')
        if a.go and 'youtube' in plats: yt_sync_playlists(yt_token(), st)
        return
    tok = None; failed = []
    if a.go and 'youtube' in plats: tok = yt_token(); yt_check(tok)
    for it in sorted(todo, key=lambda i: (i['n'], i['kind'] != 'long', i.get('k', 0))):
        day, new = item_day(st, it)
        if a.one_ep and new and day > dt.datetime.now(VN).date() + dt.timedelta(days=AHEAD): continue   # đủ lịch rồi, để lượt sau
        due = dt.datetime.fromisoformat(a.at).replace(tzinfo=VN) if a.at else when(it, day)
        s = st.setdefault(it['id'], {}); s['day'] = day.isoformat()
        st.setdefault('days', {}).setdefault(it['ep'], day.isoformat())
        for p in plats:
            if s.get(p, {}).get('state') in ('uploaded', 'queued'): continue
            print(f"{'GỬI' if a.go else 'CHẠY THỬ'} {it['id']:9} -> {p:8} hẹn {due.isoformat(timespec='minutes')}  {it['title'][:50]}")
            if not a.go: continue
            try:
                if p == 'youtube':
                    f = ensure(it['file']); s[p] = up_youtube(it, due, f, tok)
                else: s[p] = up_buffer(it, p, due)
                print('   OK', s[p].get('id'))
            except Exception as e:  # noqa
                s[p] = {'state': 'error', 'error': str(e)[:300]}; print('   LỖI:', e); failed.append(f"{it['id']}/{p}")
            jsave(STATE, st)
    if a.go and tok: yt_sync_playlists(tok, st)
    if not a.go: print('\n(chạy thử, chưa gửi gì; thêm --go để gửi thật)')
    if failed: sys.exit(f"ĐĂNG LỖI {len(failed)} bài: {', '.join(failed)}")   # để GitHub báo thất bại và gửi thư


# ---------------------------------------------------------------- kiểm tra bài Facebook/TikTok đã lên thật chưa
POST_FIELDS = '{ status sentAt externalLink error { message } metrics { type value } }'


def cmd_check(a):
    st = jload(STATE, {}); soc = jload(SOCIAL, {}); now = dt.datetime.now(dt.timezone.utc); want = []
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
            if bad and not soc.get(k, {}).get(p, {}).get('bad'): new_bad.append(f'{k}/{p}: {bad}')
            soc.setdefault(k, {})[p] = dict(status=r.get('status'), bad=bad[:200], link=r.get('externalLink'), views=m.get('views') or m.get('impressions') or 0,
                                            reach=m.get('reach') or 0, reactions=m.get('reactions') or 0)
    jsave(SOCIAL, soc); print(f'đã kiểm tra {len(want)} bài Facebook/TikTok')
    if new_bad: sys.exit('BÀI CHƯA LÊN:\n' + '\n'.join(new_bad))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('plan'); sp.add_parser('auth'); sp.add_parser('check'); p = sp.add_parser('push'); p.add_argument('--dry', action='store_true'); p.add_argument('--ep', nargs='*', help='chỉ các tập này, vd ep01')
    th = sp.add_parser('thumbs'); th.add_argument('--ep', nargs='*')
    r = sp.add_parser('run'); r.add_argument('--one-ep', action='store_true'); r.add_argument('--go', action='store_true'); r.add_argument('--at', help='ép giờ đăng (giờ VN), vd 2026-12-24T16:00, cho mọi bài của lượt chạy này'); r.add_argument('--platforms', nargs='+', default=['youtube', 'facebook', 'tiktok'])
    a = ap.parse_args(); {'plan': cmd_plan, 'push': cmd_push, 'auth': cmd_auth, 'run': cmd_run, 'thumbs': cmd_thumbs, 'check': cmd_check}[a.cmd](a)
