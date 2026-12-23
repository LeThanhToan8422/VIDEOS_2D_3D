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

## Quy tắc đã được người dùng duyệt (ep01 cảnh 1–3, 2026-12-23) – giữ cho mọi tập sau
- **Giọng:** chỉ dùng VieNeu local. Luôn chạy `voicefx.tighten_dir(raw, out, tempo=1.08)` rồi mới ghi `dur.json`; không dùng wav thô (60% là khoảng lặng → "sượng", dài ngắn thất thường). Giọng đã chọn được người dùng khen "okie".
- **Nhịp + diễn xuất:** dựng bằng `Timeline` + `acting` (biểu cảm lố, kind theo từng câu thoại); không để khoảng lặng nhiều giây giữa các câu.
- **Cảnh hội thoại mới:** dùng `engine/play.py` (sinh `lines.py` bằng `tools/gen_lines.py`). Hàm render phải ở mức module (Windows spawn không pickle được hàm lồng).
- **Chạy qua đêm:** chỉ dùng `python series/tay_du_ky/tools/run_ep.py epXX` (chạy tiếp được, kiểm tra từng bước, ghi `C:\Users\as\tdk_work\run_epXX.status.txt`). Không dùng chuỗi lệnh shell không kiểm tra lỗi. Trước khi treo máy: thử 1 khung + `audio.py` cho MỌI cảnh. Máy phải tắt chế độ ngủ.
- **Output:** tên không có đuôi phiên bản (`epXX_sceneYY.mp4`, `epXX_FULL.mp4`, `shorts/epXX_short_N.mp4`); bản mới ghi đè bản cũ, không để file thừa.
