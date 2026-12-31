# Chạy trên máy khác

## Cài
1. Windows, Python 3.13, Git, ffmpeg (có trong PATH), Microsoft Edge, Blender 4.5.
2. `pip install -r requirements.txt`
3. Claude Code (đã đăng nhập) để Sếp và các vai dùng được.
4. Giọng đọc cần thêm một venv VieNeu và eSpeak NG.

## Chép tay
`secrets/` (youtube.json, buffer.json, github.json). **Không commit.**

## Chạy
Chạy `python -m core.cli status` để xem tình hình.

## Lưu ý
- **Chỉ một máy bật render và tự đăng.** Hai máy cùng chạy sẽ render trùng và ghi đè sổ đăng của nhau.
- Hàng đợi render nằm ở `tdk_work`, máy mới bắt đầu với hàng đợi trống.
