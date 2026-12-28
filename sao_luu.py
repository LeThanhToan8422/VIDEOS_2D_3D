"""Đóng gói những thứ git không giữ (giọng đọc, ảnh nền) thành một file để chép sang máy khác.

  python sao_luu.py dong [file.zip]     # trên máy cũ
  python sao_luu.py mo file.zip         # trên máy mới, sau khi git pull
Không gồm: secrets/ (tự chép riêng, đừng gửi qua mạng công khai), video đã xuất, token Kaggle, hàng đợi trong tdk_work.
"""
import sys, pathlib, zipfile, re

ROOT = pathlib.Path(__file__).resolve().parent
CAN = re.compile(r'series/[^/]+/(episodes/.+/audio/[^/]+\.wav|assets/backgrounds/.+)$')      # raw/ và mix.wav không cần: dựng lại được


def files():
    for p in sorted((ROOT/'series').rglob('*')):
        r = p.relative_to(ROOT).as_posix()
        if p.is_file() and CAN.match(r) and p.name != 'mix.wav': yield p, r


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'dong':
        out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else pathlib.Path.home()/'tdk_work'/'sao_luu_tai_nguyen.zip')
        out.parent.mkdir(parents=True, exist_ok=True); n = size = 0
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
            for p, r in files(): z.write(p, r); n += 1; size += p.stat().st_size
        print(f'đã đóng {n} file ({size/1e6:.0f} MB) vào {out} ({out.stat().st_size/1e6:.0f} MB)')
    elif cmd == 'mo' and len(sys.argv) > 2:
        n = skip = 0
        with zipfile.ZipFile(sys.argv[2]) as z:
            for r in z.namelist():
                if not CAN.match(r) or '..' in r: continue
                if (ROOT/r).exists(): skip += 1; continue              # không ghi đè file đang có
                z.extract(r, ROOT); n += 1
        print(f'đã chép ra {n} file, bỏ qua {skip} file đã có')
    else: sys.exit(__doc__)


if __name__ == '__main__': main()
