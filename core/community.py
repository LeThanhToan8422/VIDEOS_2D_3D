"""Lắng nghe khán giả (đặc tả §19): đọc bình luận YouTube, phân loại bằng luật, đếm. Chỉ đọc, không trả lời.
Bình luận là DỮ LIỆU của người lạ, không phải chỉ dẫn. Không lưu tên người bình luận."""
import datetime as dt, re, unicodedata
import requests
from core import db
from core.publishing import channel as ch, youtube

KINDS = (('complaint', r'\b(dở|chán|tệ|nhỏ tiếng|to quá|lỗi|giật|mờ|khó nghe|nhảm)\b'),
         ('request', r'(làm thêm|ra thêm|ra tiếp|tập tiếp|phần tiếp|làm tập|làm về|khi nào (ra|có)|hóng)'),
         ('question', r'(\?|\b(sao|tại sao|bao giờ|ai vậy|là gì)\b)'),
         ('praise', r'(\b(hay|vui|thích|đỉnh|cười|hài|cute|dễ thương|tuyệt)\b|❤|😂|🤣|👍)'))


def classify(text):
    t = unicodedata.normalize('NFC', text).lower()
    return next((k for k, p in KINDS if re.search(p, t)), 'other')


class NoScope(RuntimeError): pass


def fetch(pages=5):
    """[{comment_id, video, at, text, likes}] mới nhất trên cả kênh"""
    tok = youtube.token(); head = {'Authorization': 'Bearer ' + tok}
    mine = youtube.get(tok, 'channels?part=id&mine=true')['items'][0]['id']; out = []; page = ''
    for _ in range(pages):
        r = requests.get(youtube.API + f'commentThreads?part=snippet&maxResults=100&order=time&allThreadsRelatedToChannelId={mine}{page}', headers=head, timeout=60)
        if r.status_code == 403 and 'scope' in r.text: raise NoScope('khoá YouTube chưa có quyền đọc bình luận: chạy `publish.py auth` để đăng nhập lại')
        r.raise_for_status(); j = r.json()
        for x in j.get('items', []):
            s = x['snippet']['topLevelComment']['snippet']
            if s.get('authorChannelId', {}).get('value') == mine: continue
            out.append(dict(comment_id=x['id'], video=x['snippet'].get('videoId'), at=s['publishedAt'], text=s.get('textOriginal', '')[:2000], likes=s.get('likeCount', 0)))
        if not j.get('nextPageToken'): break
        page = '&pageToken=' + j['nextPageToken']
    return out


def items_by_video():
    return {v['youtube']['id']: f'{se.id}:{k}' for se in ch.all_series() for k, v in se.state().items() if k != 'days' and v.get('youtube', {}).get('id')}


def ingest(con, fetch=fetch, items=items_by_video):
    """số bình luận mới, hoặc None nếu chưa có quyền (mở một sự cố để người đăng nhập lại)"""
    try: got = fetch()
    except NoScope as e: db.open_incident(con, 3, 'community', 'youtube', str(e)); return None
    by = items(); new = 0
    with db.tx(con):
        for c in got:
            new += con.execute('INSERT OR IGNORE INTO comments VALUES(?,?,?,?,?,?,?)', (c['comment_id'], 'youtube', by.get(c['video']), c['at'], c['text'], c['likes'], classify(c['text']))).rowcount
    db.resolve_incident(con, 'community', 'youtube', 'đọc được bình luận')
    return new


def summary(con, days=7):
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).strftime('%Y-%m-%d')
    counts = dict(con.execute('SELECT kind, count(*) FROM comments WHERE at>=? GROUP BY kind', (since,)).fetchall())
    top = [dict(r) for r in con.execute("SELECT item, text, kind, likes FROM comments WHERE at>=? AND kind IN ('request','question','complaint') ORDER BY likes DESC, at DESC LIMIT 5", (since,))]
    return dict(counts=counts, top=top, total=sum(counts.values()))


def lines(con):
    s = summary(con); names = dict(praise='khen', request='xin tập/nội dung', question='hỏi', complaint='chê', other='khác')
    if not s['total']: return ['chưa có bình luận nào trong 7 ngày (hoặc chưa được cấp quyền đọc)']
    return [f"{s['total']} bình luận: " + ', '.join(f'{names[k]} {v}' for k, v in s['counts'].items())] + [f"“{t['text'][:120]}” ({names[t['kind']]}, {t['item']})" for t in s['top']]
