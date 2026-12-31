"""Facebook + TikTok qua Buffer: tìm bài đã hẹn/đã đăng (đối chiếu), tạo bài hẹn giờ, đọc trạng thái thật."""
import datetime as dt, json
import requests
from core.publishing import channel as ch, media
from core.publishing.errors import NotSent

CREATE = '''mutation($i: CreatePostInput!){ createPost(input:$i){ __typename
  ... on PostActionSuccess { post { id status dueAt } }
  ... on MutationError { message } } }'''
LIST = '''query($i: PostsInput!, $a: String){ posts(first: 50, after: $a, input: $i){
  edges { node { id status dueAt text } } pageInfo { hasNextPage endCursor } } }'''
LIVE = ['draft', 'needs_approval', 'scheduled', 'sending', 'sent']       # bỏ 'error': bài hỏng thì được gửi lại


def post(q, v=None):
    return requests.post('https://api.buffer.com', json={'query': q, 'variables': v or {}}, headers={'Authorization': 'Bearer ' + ch.secret('buffer')['token']}, timeout=60)


def gql(q, v=None):
    r = post(q, v); r.raise_for_status(); d = r.json()
    if d.get('errors'): raise RuntimeError(json.dumps(d['errors'], ensure_ascii=False)[:400])
    return d['data']


def norm(text): return ' '.join(text.split())


class Buffer:
    def __init__(self, platform, cache=None):
        self.name = platform; self.cache = {} if cache is None else cache

    def channel(self): return ch.secret('buffer')['channels'][self.name]['id']

    def posts(self):
        """{caption: bài} của kênh này"""
        if self.name not in self.cache:
            if 'org' not in self.cache: self.cache['org'] = gql('{account{organizations{id}}}')['account']['organizations'][0]['id']
            out = {}; after = None
            while True:
                d = gql(LIST, {'i': {'organizationId': self.cache['org'], 'filter': {'channelIds': [self.channel()], 'status': LIVE}}, 'a': after})['posts']
                for e in d['edges']: out[norm(e['node']['text'])] = e['node']
                if not d['pageInfo']['hasNextPage']: break
                after = d['pageInfo']['endCursor']
            self.cache[self.name] = out
        return self.cache[self.name]

    def find(self, it, se, titles):
        for t in titles:
            n = self.posts().get(norm(ch.caption({**it, 'title': t}, se)))
            if n: return {'state': 'queued', 'id': n['id'], 'dueAt': n['dueAt'], 'note': 'đã có trên Buffer'}

    def prepare(self, it, se, due):
        channel = self.channel(); title = it['title'].replace(' #Shorts', ''); url = media.asset_url(it['file'], se)
        if it['file'] not in se.manifest(): raise NotSent(f'{it["file"]} chưa có trên Release')
        return {'channelId': channel, 'text': ch.caption(it, se), 'assets': [{'video': {'url': f"{url}?v={se.manifest()[it['file']]}", 'metadata': {'thumbnailOffset': 100}}}],
                'mode': 'customScheduled', 'dueAt': due.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'), 'schedulingType': 'automatic',
                'needsApproval': False, 'aiAssisted': True,
                'metadata': ({'tiktok': {'title': title[:90], 'isAiGenerated': True}} if self.name == 'tiktok' else {'facebook': {'type': 'post' if it['kind'] == 'long' and not se.vertical else 'reel'}})}

    def send(self, it, se, due, prepared):
        r = post(CREATE, {'i': prepared})
        if 400 <= r.status_code < 500 and r.status_code != 408: raise NotSent(f'Buffer từ chối ({r.status_code}): {r.text[:200]}')
        r.raise_for_status(); d = r.json()
        if d.get('errors') and not (d.get('data') or {}).get('createPost'):
            # lỗi máy chủ có thể xảy ra sau khi đã tạo bài: coi là không rõ, lượt sau đối chiếu
            raise RuntimeError(json.dumps(d['errors'], ensure_ascii=False)[:300])
        res = d['data']['createPost']
        if res['__typename'] != 'PostActionSuccess': raise NotSent(res.get('message') or res['__typename'])
        return {'state': 'queued', 'id': res['post']['id'], 'dueAt': res['post']['dueAt']}


POST_FIELDS = '{ status sentAt externalLink error { message } metrics { type value } }'


def numbers(metrics):
    """(view, tiếp cận, cảm xúc). Bài mới đăng, Buffer trả 0 hết khi nền tảng chưa gửi số: coi là chưa có, không phải 0"""
    m = {x['type']: x['value'] for x in metrics or []}
    views = m['views'] if 'views' in m else m.get('impressions')
    if views == 0 and m.get('reach') == 0 and not m.get('reactions'): return None, None, None
    return views, m.get('reach'), m.get('reactions')


def check(se):
    """bài Facebook/TikTok đã lên thật chưa; ghi social.json, trả về danh sách bài hỏng mới"""
    st = se.state(); soc = ch.jload(se.pub/'social.json', {}); now = dt.datetime.now(dt.timezone.utc); want = []
    for k, v in st.items():
        if k == 'days': continue
        for p in ('facebook', 'tiktok'):
            e = v.get(p, {})
            if e.get('state') != 'queued' or not e.get('id') or not e.get('dueAt'): continue
            due = dt.datetime.fromisoformat(e['dueAt'].replace('Z', '+00:00'))
            # hỏi lại: bài chưa xác nhận đã gửi, hoặc còn mới (lượt xem còn đổi)
            if due <= now and (soc.get(k, {}).get(p, {}).get('status') != 'sent' or (now - due).days <= 14): want.append((k, p, e['id'], due))
    new_bad = []
    for i in range(0, len(want), 10):
        batch = want[i:i+10]
        data = gql('query{' + ' '.join(f'a{n}: post(input: {{id: {json.dumps(x[2])}}}) {POST_FIELDS}' for n, x in enumerate(batch)) + '}')
        for n, (k, p, pid, due) in enumerate(batch):
            r = data.get(f'a{n}') or {}; views, reach, reactions = numbers(r.get('metrics'))
            late = r.get('status') != 'sent' and (now - due).total_seconds() > 6*3600
            bad = (r.get('error') or {}).get('message') or ('quá giờ hẹn mà chưa gửi' if late else '') or ('lỗi' if r.get('status') == 'error' else '')
            if bad and not soc.get(k, {}).get(p, {}).get('bad'): new_bad.append(f'{se.id}/{k}/{p}: {bad}')
            soc.setdefault(k, {})[p] = dict(status=r.get('status'), bad=bad[:200], link=r.get('externalLink'), views=views,
                                            reach=reach, reactions=reactions)
    se.save('social.json', soc); print(f'{se.name}: đã kiểm tra {len(want)} bài Facebook/TikTok'); return new_bad
