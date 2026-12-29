"""Tín hiệu "máy render còn sống": một file nhỏ (chỉ có giờ) trên GitHub Release, watchdog trên GitHub đọc giờ cập nhật.
Không tạo commit, không đụng nhánh đang làm."""
import datetime as dt, json
from core.publishing import media
from core.watch import HEARTBEAT as NAME


def beat():
    rid, up = media.release()
    old = media.assets(rid).get(NAME)
    if old: media.gh('DELETE', f"https://api.github.com/repos/{media.REPO}/releases/assets/{old['id']}").raise_for_status()
    body = json.dumps({'at': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}).encode()
    media.gh('POST', f'{up}?name={NAME}', data=body, headers={'Content-Type': 'application/json'}, timeout=60).raise_for_status()
