"""Hết hạn mức Claude: ghi mốc chờ để mọi việc gọi Claude cùng nghỉ rồi tự chạy lại, không đánh dấu là đã làm."""
import json, re, sys, time
import paths

FILE = paths.WORK.parent/'claude_pause.json'
PATTERN = r'usage limit|hit your [\w ]{0,20}limit|limit reached|out of extra usage|rate_limit_error|overloaded_error|credit balance is too low'


class Paused(RuntimeError): pass


def until():
    try: t = json.loads(FILE.read_text('utf-8'))['until']
    except (OSError, ValueError, KeyError): return 0
    return t if t > time.time() else 0


def text(): return f'Claude hết hạn mức, tự chạy lại sau {time.strftime("%H:%M %d/%m", time.localtime(until()))}' if until() else ''


def guard():
    if until(): raise Paused(text())
    try:
        sys.path.append(str(paths.ROOT)); from core import budget
        full = budget.over()
    except Exception:  # noqa – không đọc được ngân sách thì không chặn
        full = None
    if full: raise Paused(full)


def note(message):
    """message: phần báo LỖI của Claude Code (không phải nội dung trả lời). Đúng là hết hạn mức thì ném Paused."""
    if not re.search(PATTERN, message or '', re.I): return
    m = re.search(r'\|(\d{10})', message)
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps({'until': int(m[1]) if m and int(m[1]) > time.time() else time.time() + (600 if 'overloaded' in message.lower() else 3600)}), 'utf-8')      # quá tải thì chỉ nghỉ ngắn
    raise Paused(text())
