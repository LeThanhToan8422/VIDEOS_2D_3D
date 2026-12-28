# Chạy trên máy khác

## Cài
1. Windows, Python 3.13, Git, ffmpeg (có trong PATH), Microsoft Edge.
2. `pip install -r requirements.txt`
3. Claude Code (đã đăng nhập) nếu muốn viết kịch bản, phân tích, Sếp và xem hình kiểm video.

## Chép tài nguyên git không giữ
- Máy cũ: `python sao_luu.py dong` rồi chép file zip (USB, ổ đám mây riêng).
- Máy mới: `git pull`, rồi `python sao_luu.py mo <đường dẫn zip>`.
- `secrets/` chép tay (youtube.json, buffer.json, github.json). **Không commit.**

## Chạy
Bấm `start.bat`. Khung tạm ghi vào `%USERPROFILE%\tdk_work` (đổi bằng biến `TDK_WORK`).

## Lưu ý
- **Chỉ một máy bật render và tự đăng.** Hai máy cùng chạy sẽ render trùng và ghi đè sổ đăng của nhau. Máy phụ: chạy `python series/tay_du_ky/tools/control.py --no-render` và tắt "tự đăng".
- Hàng đợi render nằm ở `tdk_work`, máy mới bắt đầu hàng đợi trống: thêm tập trong văn phòng.
- Đọc giọng mới cần thêm venv VieNeu và eSpeak NG (xem README); đường dẫn trong đó là của máy cũ.
