"""Chuyển trạng thái chỉ qua đây: kiểm tra đường đi hợp lệ, điều kiện, và ghi nhật ký (from, to, actor, lý do)."""
import json
from core import agents, db

_E = 'IDEA RESEARCHING PLANNED SCRIPT_DRAFT SCRIPT_REVIEW SCRIPT_APPROVED IN_PRODUCTION QUALITY_REVIEW APPROVED READY_TO_PUBLISH SCHEDULED PUBLISHED ANALYZING COMPLETED'.split()
EPISODE = {a: {b} for a, b in zip(_E, _E[1:])}
EPISODE['IDEA'] |= {'PLANNED'}
EPISODE['PLANNED'] |= {'SCRIPT_APPROVED'}
EPISODE['SCRIPT_REVIEW'] |= {'SCRIPT_DRAFT', 'REJECTED'}
EPISODE['QUALITY_REVIEW'] |= {'REVISION_REQUIRED', 'REJECTED'}
EPISODE['REVISION_REQUIRED'] = {'IN_PRODUCTION', 'SCRIPT_DRAFT', 'REJECTED'}
EPISODE['SCHEDULED'] |= {'READY_TO_PUBLISH'}                             # huỷ lịch
EPISODE['COMPLETED'] = set()
for _s in _E[:_E.index('PUBLISHED')] + ['REVISION_REQUIRED']:            # tạm giữ / huỷ được trước khi công khai
    EPISODE[_s] |= {'ON_HOLD', 'CANCELLED'}
EPISODE['ON_HOLD'] = {s for s in _E[:_E.index('PUBLISHED')]} | {'REVISION_REQUIRED', 'CANCELLED', 'REJECTED'}
EPISODE['REJECTED'] = {'SCRIPT_DRAFT'}; EPISODE['CANCELLED'] = EPISODE['COMPLETED']

PUBLISH = {
    'PLANNED': {'SCHEDULED', 'SUBMITTING', 'CANCELLED'},
    'SUBMITTING': {'SCHEDULED', 'PUBLISHED', 'UNKNOWN', 'FAILED'},
    'SCHEDULED': {'PUBLISHED', 'UNKNOWN', 'FAILED', 'CANCELLED'},
    'UNKNOWN': {'SCHEDULED', 'PUBLISHED', 'FAILED'},                    # phải đối chiếu; KHÔNG quay lại SUBMITTING
    'FAILED': {'SUBMITTING', 'SCHEDULED', 'PUBLISHED', 'CANCELLED'},     # hai đích giữa: đối chiếu thấy bài vẫn còn
    'PUBLISHED': EPISODE['COMPLETED'], 'CANCELLED': EPISODE['COMPLETED'],
}


class Rejected(Exception): pass


def _move(con, table, key, ident, graph, to, actor, reason, correlation_id):
    row = con.execute(f'SELECT * FROM {table} WHERE {key}=?', (ident,)).fetchone()
    if not row: raise Rejected(f'không có {ident}')
    if to not in graph.get(row['status'], ()): raise Rejected(f'{ident}: không được chuyển {row["status"]} -> {to}')
    if not actor or not reason: raise Rejected('phải có người thực hiện và lý do')
    con.execute(f'UPDATE {table} SET status=?, updated_at=? WHERE {key}=?', (to, db.now(), ident))
    db.audit(con, actor, f'{table}.status', ident, row['status'], to, reason, correlation_id)
    return row


def bar(root, sid):
    """mức đạt riêng series khai ở series.json, khối "review" {reference, pass}; không khai thì 0"""
    try: v = json.loads((root/'series'/sid/'series.json').read_text('utf-8'))['review']['pass']
    except (OSError, ValueError, KeyError, TypeError): return 0
    return v if isinstance(v, (int, float)) and 0 <= v <= 10 else 10          # khai sai thì chặn, không nới


def blind(root, sid):
    """series chấm mù (series.json: review.method = "blind"): phải có báo cáo qa.blind đạt mới được duyệt"""
    try: return json.loads((root/'series'/sid/'series.json').read_text('utf-8'))['review']['method'] == 'blind'
    except (OSError, ValueError, KeyError, TypeError): return False


def episode(con, episode_id, to, actor, reason, correlation_id=None, floor=None, root=None):
    from core import config, importer
    with db.tx(con):
        if to == 'APPROVED':
            agents.require(con, actor, 'approve.content')
            rows = con.execute("SELECT reviewer, gates_passed, score FROM qa_reports WHERE episode_id=? AND reviewer!='qa.preview' ORDER BY created_at, rowid", (episode_id,)).fetchall()
            latest = {r['reviewer']: r for r in rows}                  # mỗi người kiểm chỉ tính báo cáo mới nhất
            scored = [r['score'] for r in rows if r['score'] is not None]
            need = config.get(con, 'quality.floor' if actor == 'ceo' and config.get(con, 'quality.boss_floor') else 'quality.pass')
            need = max(need, bar(root or importer.ROOT, episode_id.split(':')[0]))      # mức riêng series chỉ siết thêm
            if blind(root or importer.ROOT, episode_id.split(':')[0]) and not ('qa.blind' in latest and latest['qa.blind']['gates_passed']):
                raise Rejected(f'{episode_id}: series chấm mù, chưa có kết quả mù đạt (bằng hoặc hơn kênh mẫu)')
            if not latest or not all(r['gates_passed'] for r in latest.values()) or not scored or scored[-1] < need:
                raise Rejected(f'{episode_id}: chưa có báo cáo kiểm duyệt đạt (hard gate + điểm >= {need})')
        _move(con, 'episodes', 'episode_id', episode_id, EPISODE, to, actor, reason, correlation_id)


def publish(con, publish_job_id, to, actor, reason, platform_post_id=None, url=None, error=None, correlation_id=None):
    with db.tx(con):
        row = con.execute('SELECT platform_post_id FROM publish_jobs WHERE publish_job_id=?', (publish_job_id,)).fetchone()
        if to in ('SCHEDULED', 'PUBLISHED') and not (platform_post_id or (row and row['platform_post_id'])):
            raise Rejected(f'{publish_job_id}: không được {to} khi chưa có ID bài trên nền tảng')
        _move(con, 'publish_jobs', 'publish_job_id', publish_job_id, PUBLISH, to, actor, reason, correlation_id)
        con.execute('UPDATE publish_jobs SET platform_post_id=coalesce(?, platform_post_id), url=coalesce(?, url), error=? WHERE publish_job_id=?',
                    (platform_post_id, url, error, publish_job_id))
