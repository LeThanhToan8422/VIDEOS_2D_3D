"""Hard gate thông tin riêng tư / bí mật (đặc tả §12.1): chữ sẽ hiện hoặc đọc trong video và tiêu đề đăng
không được có email, số điện thoại, khoá truy cập. Chỉ bắt theo mẫu; không thay được việc xem lại nội dung."""
import json, pathlib, re

PATTERNS = {
    'email': r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',
    'số điện thoại': r'(?<![\d.])(?:\+84|0)(?:[ .-]?\d){9}(?![\d.])',
    'khoá truy cập': r'ghp_[A-Za-z0-9]{30,}|github_pat_\w{40,}|sk-ant-[\w-]{20,}|AIza[\w-]{35}|ya29\.[\w-]{30,}',
}


def scan(text): return [name for name, pat in PATTERNS.items() if re.search(pat, text)]


def episode(root, sid, number):
    """lỗi của một tập; không in ra chính dữ liệu bị bắt"""
    sd = pathlib.Path(root)/'series'/sid; bad = []
    files = [*sd.glob(f'*MUA*/TAP_{number:02d}*.md'), *sd.glob(f'scripts/ep{number:02d}.ep')]
    for f in files:
        bad += [f'{f.name}: có {x}' for x in scan(f.read_text('utf-8', 'replace'))]
    try: meta = json.loads((sd/'publish'/'meta.json').read_text('utf-8')).get(str(number)) or {}
    except (OSError, ValueError): meta = {}
    return bad + [f'tiêu đề/mô tả tập {number}: có {x}' for x in scan(json.dumps(meta, ensure_ascii=False))]
