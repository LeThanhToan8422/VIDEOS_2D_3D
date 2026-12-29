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


def seed(con):
    with db.tx(con):
        for aid, name, role, level, caps in ROSTER:
            con.execute('INSERT OR IGNORE INTO agents(agent_id, name, role, level, capabilities, updated_at) VALUES(?,?,?,?,?,?)', (aid, name, role, level, db.dumps(caps), db.now()))


def allowed(con, agent_id, action):
    row = con.execute('SELECT capabilities, enabled FROM agents WHERE agent_id=?', (agent_id,)).fetchone()
    return bool(row and row['enabled'] and f'"{action}"' in row['capabilities'])
