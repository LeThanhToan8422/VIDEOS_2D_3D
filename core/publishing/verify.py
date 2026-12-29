"""Kiểm tra sau đăng (đặc tả §17.1): hỏi nền tảng xem bài đã hẹn có thật sự còn đó / đã công khai chưa.
CHỈ ĐỌC nền tảng và sổ đăng; kết quả ghi vào database và sự cố. Không hỏi được thì không đổi gì."""
import datetime as dt
from core import config, db, state
from core.publishing import buffer, youtube

POSTS = '''query($i: PostsInput!, $a: String){ posts(first: 50, after: $a, input: $i){
  edges { node { id status dueAt externalLink error { message } } } pageInfo { hasNextPage endCursor } } }'''


def when(text): return dt.datetime.fromisoformat(text.replace('Z', '+00:00')) if text else None


def judge_youtube(video, now, grace):
    """(trạng thái, url, lỗi); video = một phần tử của videos.list, None nếu kênh không trả về"""
    if video is None: return 'UNKNOWN', None, 'không còn thấy trên kênh'
    s = video['status']; url = f"https://youtu.be/{video['id']}"
    if s.get('uploadStatus') in ('failed', 'rejected', 'deleted'):
        return 'FAILED', url, f"YouTube: {s['uploadStatus']} {s.get('failureReason') or s.get('rejectionReason') or ''}".strip()
    if s.get('privacyStatus') == 'public': return 'PUBLISHED', url, None
    due = when(s.get('publishAt'))
    if s.get('privacyStatus') == 'private' and due:
        if now <= due + grace: return 'SCHEDULED', url, None
        return 'UNKNOWN', url, 'quá giờ hẹn mà vẫn riêng tư'
    return 'UNKNOWN', url, f"chế độ {s.get('privacyStatus')}, không có giờ hẹn"


def judge_buffer(post, now, grace):
    if post is None: return 'UNKNOWN', None, 'không còn thấy trên Buffer'
    url = post.get('externalLink'); error = (post.get('error') or {}).get('message')
    if post['status'] == 'sent': return 'PUBLISHED', url, None
    if post['status'] == 'error' or error: return 'FAILED', url, f'Buffer: {error or "lỗi"}'
    if post['status'] in ('draft', 'needs_approval'): return 'UNKNOWN', url, f"bài đang ở trạng thái {post['status']}, sẽ không tự đăng"
    due = when(post.get('dueAt'))
    if due and now > due + grace: return 'UNKNOWN', url, 'quá giờ hẹn mà chưa gửi'
    return 'SCHEDULED', url, None


def youtube_videos(ids):
    tok = youtube.token(); youtube.check_channel(tok); out = {}
    for i in range(0, len(ids), 50):
        for v in youtube.get(tok, 'videos?part=status&maxResults=50&id=' + ','.join(ids[i:i+50]))['items']: out[v['id']] = v
    return out


def buffer_posts(platform):
    b = buffer.Buffer(platform); org = buffer.gql('{account{organizations{id}}}')['account']['organizations'][0]['id']
    out = {}; after = None
    while True:
        d = buffer.gql(POSTS, {'i': {'organizationId': org, 'filter': {'channelIds': [b.channel()], 'status': buffer.LIVE + ['error']}}, 'a': after})['posts']
        for e in d['edges']: out[e['node']['id']] = e['node']
        if not d['pageInfo']['hasNextPage']: return out
        after = d['pageInfo']['endCursor']


def fetch(platform, ids):
    return youtube_videos(ids) if platform == 'youtube' else buffer_posts(platform)


def run(con, fetch=fetch, now=None):
    """đối chiếu mọi bài chưa xác nhận đã công khai. Trả về {'PUBLISHED': n, ..., 'problems': [...], 'unreachable': [...]}"""
    now = now or dt.datetime.now(dt.timezone.utc); grace = dt.timedelta(hours=config.get(con, 'publish.verify_grace_hours'))
    rows = con.execute("SELECT * FROM publish_jobs WHERE platform_post_id IS NOT NULL AND status IN ('SCHEDULED','UNKNOWN','FAILED')").fetchall()
    report = dict(PUBLISHED=0, SCHEDULED=0, UNKNOWN=0, FAILED=0, problems=[], unreachable=[])
    for platform in sorted({r['platform'] for r in rows}):
        mine = [r for r in rows if r['platform'] == platform]
        try: found = fetch(platform, [r['platform_post_id'] for r in mine])
        except (Exception, SystemExit) as e:                      # sai kênh / thiếu khoá cũng là "không hỏi được"
            report['unreachable'].append(f'{platform}: {type(e).__name__}')
            db.open_incident(con, 3, 'publish', platform, f'không hỏi được nền tảng ({type(e).__name__})'); continue
        db.resolve_incident(con, 'publish', platform, 'hỏi được nền tảng')
        judge = judge_youtube if platform == 'youtube' else judge_buffer
        for r in mine:
            status, url, error = judge(found.get(r['platform_post_id']), now, grace); key = r['idempotency_key']
            with db.tx(con):
                if status != r['status']:
                    state.publish(con, r['publish_job_id'], status, 'verify', error or 'nền tảng xác nhận')
                con.execute('UPDATE publish_jobs SET url=coalesce(?, url), error=?, verified_at=?, updated_at=? WHERE publish_job_id=?',
                            (url, error, db.now(), db.now(), r['publish_job_id']))
                if error:
                    db.open_incident(con, 3, 'publish', key, error); report['problems'].append(f'{key}: {error}')
                else: db.resolve_incident(con, 'publish', key, f'đối chiếu: {status}')
            report[status] += 1
    return report
