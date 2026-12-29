"""Phân loại lỗi để xử đúng cách (không dùng một quy tắc thử lại chung):
quota -> chờ, không tính lần thử; auth -> dừng ngay, báo đăng nhập lại; input -> dừng ngay, sửa đầu vào;
transient, unknown -> thử lại lùi dần tới trần rồi dead-letter."""
import re

QUOTA = r'usage limit|rate.?limit|quota|quá hạn mức|hết hạn mức|\b429\b'
AUTH = r'invalid_grant|invalid authentication|unauthorized|\b401\b|insufficient.*scope|khoá .*(hết hạn|không dùng được)|chưa có secrets/'
INPUT = r'\b(400|422)\b|không có handler|unsupported'
TRANSIENT = r'\b5\d\d\b|timed? ?out|timeout|connection|temporarily|mất mạng|reset by peer|database is locked'
NEXT = {'quota': 'chờ hạn mức mới rồi tự chạy lại', 'auth': 'đăng nhập / cấp lại khoá, rồi retry-dead', 'input': 'sửa đầu vào, rồi retry-dead',
        'transient': 'kiểm dịch vụ ngoài, rồi retry-dead', 'unknown': 'đọc nhật ký tìm nguyên nhân (người sửa mã), rồi retry-dead'}


def classify(error):
    """error: ngoại lệ hoặc chuỗi"""
    if isinstance(error, FileNotFoundError): return 'input'
    if isinstance(error, (ConnectionError, TimeoutError)): return 'transient'
    text = str(error).lower()
    return next((kind for kind, pattern in (('quota', QUOTA), ('auth', AUTH), ('transient', TRANSIENT), ('input', INPUT)) if re.search(pattern, text)), 'unknown')


def retry_after(error):
    m = re.search(r'retry.?after\D{0,3}(\d+)', str(error).lower())
    return min(int(m[1]), 86400) if m else 3600
