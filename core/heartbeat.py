"""Tín hiệu "máy render còn sống": một file nhỏ (chỉ có giờ) trên GitHub Release, watchdog trên GitHub đọc giờ cập nhật.
Không tạo commit, không đụng nhánh đang làm."""
import datetime as dt, json, time
from core.publishing import media
from core.watch import HEARTBEAT as NAME


def summary(con):
    """chỉ số đếm và ngày, không có nội dung riêng: tệp này nằm trên Release công khai"""
    q = lambda sql, *a: con.execute(sql, a).fetchone()
    drill = q("SELECT after, at FROM audit_events WHERE action='backup.drill' ORDER BY id DESC LIMIT 1")
    return dict(dead=q("SELECT count(*) FROM tasks WHERE status='DEAD_LETTER'")[0], stalled=q("SELECT count(*) FROM tasks WHERE status='RUNNING' AND lease_until<?", time.time())[0],
                severe=q('SELECT count(*) FROM incidents WHERE resolved_at IS NULL AND severity<=2')[0],
                backup_ok_at=drill['at'] if drill and '"ok": true' in drill['after'] else None)


def beat(vitals=None):
    rid, up = media.release()
    old = media.assets(rid).get(NAME)
    if old: media.gh('DELETE', f"https://api.github.com/repos/{media.REPO}/releases/assets/{old['id']}").raise_for_status()
    body = json.dumps({'at': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), **(vitals or {})}).encode()
    media.gh('POST', f'{up}?name={NAME}', data=body, headers={'Content-Type': 'application/json'}, timeout=60).raise_for_status()
