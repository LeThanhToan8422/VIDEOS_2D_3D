"""Danh bạ nhân sự: vai, cấp quyền (A tự làm, B Claude quyết trong policy) và việc được phép. Level C không vai nào có."""
from core import db

A, B = 'A', 'B'
ROSTER = [
    ('ceo', 'Sếp Claude', 'CEO', B, ['decide', 'approve.content', 'schedule', 'publish', 'config.tune', 'series.pause']),
    ('research', 'Minh', 'Nghiên cứu', A, ['research', 'report']),
    ('writer', 'An', 'Biên kịch', A, ['script.write', 'script.revise']),
    ('producer', 'Khôi', 'Sản xuất', A, ['scene.build', 'voice', 'render']),
    ('qa', 'Thảo', 'Kiểm duyệt', A, ['qa.technical', 'qa.content']),
    ('designer', 'Vy', 'Thiết kế', A, ['title', 'thumbnail']),
    ('keeper', 'Phúc', 'Kho', A, ['asset.register', 'asset.backup', 'temp.clean']),
    ('publisher', 'Long', 'Phát hành', B, ['publish', 'publish.verify']),
    ('analyst', 'Linh', 'Phân tích', A, ['analytics.collect', 'analytics.report']),
    ('engineer', 'Kỹ thuật', 'Engineer', A, ['code.branch', 'code.test']),
]


# tác nhân hệ thống (không phải nhân sự) và việc chúng được làm
SYSTEM = {'orchestrator': ['approve.content']}


def require(con, actor, action):
    """chặn ở backend: chủ sở hữu được mọi việc; nhân sự theo danh bạ (bị tắt thì không được gì)"""
    if actor == 'owner': return
    row = con.execute('SELECT enabled FROM agents WHERE agent_id=?', (actor,)).fetchone()
    caps = SYSTEM.get(actor) or next((c for aid, _, _, _, c in ROSTER if aid == actor), [])
    if action not in caps or (row and not row['enabled']): raise PermissionError(f'{actor} không được làm: {action}')


def seed(con):
    with db.tx(con):
        for aid, name, role, level, caps in ROSTER:
            con.execute('INSERT OR IGNORE INTO agents(agent_id, name, role, level, capabilities, updated_at) VALUES(?,?,?,?,?,?)', (aid, name, role, level, db.dumps(caps), db.now()))


def allowed(con, agent_id, action):
    row = con.execute('SELECT capabilities, enabled FROM agents WHERE agent_id=?', (agent_id,)).fetchone()
    return bool(row and row['enabled'] and f'"{action}"' in row['capabilities'])
