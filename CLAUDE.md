# VIDEOS_2D_3D – hướng dẫn cho Claude

Xem `README.md` để biết cấu trúc repo và cách chạy. Engine dùng chung ở `engine/`; mỗi series nằm trong `series/<tên>/`.

## Series hiện tại: "Tây Du Ký: Đường Tăng 4.0" (`series/tay_du_ky/`)
Hài 2D chibi, ngang 1920x1080, 24fps, thoại tiếng Việt (VieNeu-TTS). Ep01 – cảnh 1 (phòng lab) và cảnh 2 (chùa) đã dựng.
- **Đọc trước khi làm:** `series/tay_du_ky/docs/DESIGN_RULES.md` (quy tắc nhân vật + bối cảnh + rubric) và `docs/REVIEW_LOG.md` (kết quả duyệt).
- Claude đóng 2 vai: người thiết kế + người review KHÓ TÍNH, OCD. **Mọi hạng mục phải >= 9/10 mới được dùng/báo đạt; dưới 9 là KHÔNG ĐẠT.** Nhìn ảnh thật ở 3 mức (toàn khung, crop 100%, ghép nhân vật vào cảnh) trước khi chấm, ghi vào REVIEW_LOG.md, báo điểm thật cho người dùng. Điểm của người dùng là quyết định cuối.
- Không tự ý đổi thiết kế nhân vật đã duyệt. Giọng đã chọn: Lê Minh/Đường Tăng = "Adam bựa", tiểu hòa thượng = "Xuân Vĩnh", System = "Minh Đức", Ngộ Không = "Quang Sơn" (người dùng chưa xác nhận giọng).

## Quy ước kỹ thuật
- Script vào qua `engine/paths.py` (bootstrap 6 dòng đầu mỗi file). Không hardcode `build/`; dùng `paths.WORK`, `paths.BG_DIR`.
- Khung render tạm ở `C:\Users\as\tdk_work\` (ổ D còn ít chỗ). Xóa khung sau khi ghép xong mp4.
- Windows + Git Bash; Python 3.13 có pycairo/numpy/opencv/Pillow. TTS chỉ trong venv ở `C:\Users\as\tdk01\.venv` (xem README).
- Chỉ gửi nội dung kịch bản (không có thông tin cá nhân) cho dịch vụ TTS. Không tự tắt trình duyệt/lấy cookie người dùng.
- Không xoá dữ liệu của người dùng khi chưa được hỏi (người dùng đã cho phép xoá video01 – đã xoá).
