"""YouTube: tìm bài đã có (đối chiếu), upload hẹn giờ, thumbnail, danh sách phát."""
import datetime as dt, json, re
import requests
from core.publishing import channel as ch, media
from core.publishing.errors import NotSent

API = 'https://www.googleapis.com/youtube/v3/'
UPLOAD = 'https://www.googleapis.com/upload/youtube/v3/'


def token():
    s = ch.secret('youtube')
    r = requests.post('https://oauth2.googleapis.com/token', data={'client_id': s['client_id'], 'client_secret': s['client_secret'],
                      'refresh_token': s['refresh_token'], 'grant_type': 'refresh_token'}, timeout=60); r.raise_for_status(); return r.json()['access_token']


def get(tok, path):
    """lỗi HTTP phải thành ngoại lệ: trả lời lỗi mà coi là 'không có bài' sẽ đăng trùng"""
    r = requests.get(API + path, headers={'Authorization': 'Bearer ' + tok}, timeout=60); r.raise_for_status(); return r.json()


def pages(tok, path):
    pt = ''
    while True:
        r = get(tok, path + pt)
        yield from r.get('items', [])
        if not r.get('nextPageToken'): return
        pt = '&pageToken=' + r['nextPageToken']


def check_channel(tok):
    want = ch.CFG['youtube_channel']; name = get(tok, 'channels?part=snippet&mine=true')['items'][0]['snippet']['title']
    if want.lower() not in name.lower(): raise SystemExit(f'SAI KÊNH: token trỏ tới "{name}", cần "{want}". Dừng.')
    print('Kênh YouTube:', name)


class YouTube:
    name = 'youtube'

    def __init__(self): self._tok = None; self._mine = None

    @property
    def tok(self):
        if not self._tok:
            tok = token(); check_channel(tok); self._tok = tok
        return self._tok

    def mine(self):
        """{tiêu đề: id} mọi video trên kênh, kể cả đang hẹn giờ"""
        if self._mine is None:
            up = get(self.tok, 'channels?part=contentDetails&mine=true')['items'][0]['contentDetails']['relatedPlaylists']['uploads']
            self._mine = {i['snippet']['title']: i['snippet']['resourceId']['videoId'] for i in pages(self.tok, f'playlistItems?part=snippet&maxResults=50&playlistId={up}')}
        return self._mine

    def find(self, it, se, titles):
        for t in titles:
            if t in self.mine(): return {'state': 'uploaded', 'id': self.mine()[t], 'note': 'đã có trên kênh'}

    def prepare(self, it, se, due):
        """mọi việc chưa tạo ra video: tải file, mở phiên upload"""
        f = media.ensure(it['file'], se)
        if not f: raise NotSent(f'không có file {it["file"]}')
        body = {'snippet': {'title': it['title'], 'description': it['description'], 'tags': it['tags'], 'categoryId': '24', 'defaultLanguage': 'vi', 'defaultAudioLanguage': 'vi'},
                'status': {'privacyStatus': 'private', 'publishAt': due.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'),
                           'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': True}}
        size = f.stat().st_size
        r = requests.post(UPLOAD + 'videos?uploadType=resumable&part=snippet,status',
                          headers={'Authorization': 'Bearer ' + self.tok, 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(size)},
                          data=json.dumps(body, ensure_ascii=False).encode('utf-8'), timeout=120); r.raise_for_status()
        return r.headers['Location'], f, size

    def send(self, it, se, due, prepared):
        url, f, size = prepared
        with open(f, 'rb') as fh:
            r = requests.put(url, data=fh, headers={'Content-Type': 'video/mp4', 'Content-Length': str(size)}, timeout=3600)
        if 400 <= r.status_code < 500 and r.status_code != 408: raise NotSent(f'YouTube từ chối ({r.status_code}): {r.text[:200]}')
        r.raise_for_status(); vid = r.json()['id']
        return {'state': 'uploaded', 'id': vid, 'thumb': thumb(self.tok, vid, it['id'], se)}


def thumb(tok, vid, item_id, se):
    """thumbnail riêng publish/thumbs/<id>.jpg; lỗi thì bỏ qua, video vẫn đăng"""
    f = se.pub/'thumbs'/f'{item_id}.jpg'
    if not f.exists(): return 'không có ảnh'
    try:
        r = requests.post(UPLOAD + f'thumbnails/set?videoId={vid}', data=f.read_bytes(),
                          headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'image/jpeg'}, timeout=120); r.raise_for_status(); return 'ok'
    except (OSError, requests.RequestException) as e: return 'lỗi: ' + str(e)[:150]


def sync_playlists(tok, st, se):
    """tạo (nếu chưa có) 2 danh sách phát của series và thêm mọi video đã đăng chưa có trong danh sách. Chạy lại vẫn an toàn."""
    H = {'Authorization': 'Bearer ' + tok}
    mine = {x['snippet']['title']: x['id'] for x in pages(tok, 'playlists?part=snippet&mine=true&maxResults=50')}
    for title, want_short in ((se.pl_full, False), (se.pl_short, True)):
        pl = mine.get(title)
        if not pl and not any(k != 'days' and k.endswith('-full') != want_short and v.get('youtube', {}).get('state') == 'uploaded' for k, v in st.items()): continue
        if not pl:
            r = requests.post(API + 'playlists?part=snippet,status', headers=H, timeout=60, json={'snippet': {'title': title, 'defaultLanguage': 'vi',
                              'description': se.pl_desc}, 'status': {'privacyStatus': 'public'}})
            r.raise_for_status(); pl = r.json()['id']; print('Tạo danh sách:', pl)
        have = {x['snippet']['resourceId']['videoId'] for x in pages(tok, f'playlistItems?part=snippet&maxResults=50&playlistId={pl}')}
        def key(k):
            m = re.match(r'ep(\d+)-(full|s(\d+))', k); return int(m[1]), int(m[3] or 0)
        for k in sorted((k for k in st if re.match(r'ep\d+-(full|s\d+)$', k)), key=key):
            y = st[k].get('youtube', {}); vid = y.get('id')
            if not vid or y.get('state') != 'uploaded' or k.endswith('-full') == want_short or vid in have: continue
            r = requests.post(API + 'playlistItems?part=snippet', headers=H, timeout=60, json={'snippet': {'playlistId': pl, 'resourceId': {'kind': 'youtube#video', 'videoId': vid}}})
            print('  +', k, 'vào', title[-10:], r.status_code); have.add(vid)
