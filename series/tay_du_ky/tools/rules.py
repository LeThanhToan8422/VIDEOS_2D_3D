"""Noi quy tung vai (series/noi_quy.json, sua duoc bang tay).
how: chan = ma nguon chan that | kiem = may kiem va bao | dan = gui kem cho Claude | nguoi = nguoi phai xem."""
import datetime as dt, json, re
import paths

FILE = paths.ROOT/'series'/'noi_quy.json'
MIN_RENDER_GB = 5


def load():
    try: return json.loads(FILE.read_text('utf-8'))
    except (OSError, ValueError): return {}


def prompt(role):
    """doan noi quy chen vao loi dan Claude cua vai nay"""
    lines = [f'- {r["text"]}' for r in load().get(role, []) if r.get('how') == 'dan']
    return 'NỘI QUY BẮT BUỘC:\n' + '\n'.join(lines) if lines else ''


def script_problems(text):
    bad = []
    if not re.search(r'TẬP\s+\d+', text[:400], re.I): bad.append('thiếu số tập ở đầu')
    if 'THỂ LOẠI' not in text.upper(): bad.append('thiếu dòng THỂ LOẠI')
    n = len(set(re.findall(r'^[#*\s]*CẢNH\s+(\d+)', text, re.M | re.I)))
    if n < 8: bad.append(f'chỉ có {n} cảnh')
    return bad


def checks(d):
    """{ma kiem tra: (dat?, chi tiet)} tu trang thai hien tai cua trung tam"""
    disks = d.get('disks') or {}; low = min(disks.values(), default=999)
    drafts = [f'{f.stem[:6]}: {", ".join(b)}' for f in sorted((paths.SERIES_DIR/'publish'/'drafts').glob('TAP_*.md')) if (b := script_problems(f.read_text('utf-8')))]
    posts = [e for e in d.get('errors', []) if ' / ' in e] + [f'{k} chưa công khai' for k in d.get('late', [])]
    day = (d.get('analysis') or {}).get('date'); age = (dt.date.today() - dt.date.fromisoformat(day)).days if day else None
    free = f'còn {low} GB'
    return {
        'kich_ban': (not drafts, '; '.join(drafts) or 'bản nháp đúng khuôn'),
        'dia_render': (low >= MIN_RENDER_GB, free),
        'render_loi': (not d.get('failed'), ', '.join(d.get('failed', [])) or 'không có tập hỏng'),
        'video_loi': (not d.get('held'), '; '.join(f'{k}: {v}' for k, v in (d.get('held') or {}).items()) or 'không có video bị giữ'),
        'bai_loi': (not posts, '; '.join(posts[:3]) or 'không có bài lỗi'),
        'phan_tich_moi': (age is not None and age <= 8, f'bản gần nhất {age} ngày trước' if age is not None else 'chưa có'),
        'dia_kho': (low >= 8, free),
        'du_video': (d.get('days', 0) >= 5, f'đủ {d.get("days", 0)} ngày'),
    }


def board(d):
    res = checks(d)
    return {role: [dict(r, ok=res[r['check']][0], detail=res[r['check']][1]) if r.get('check') in res else r for r in items] for role, items in load().items()}
