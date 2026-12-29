# MIN CHILL 2.0 – Render chạy trên hàng đợi mới, 2026-12-29

## Cấu trúc
- `core/render.py`: hàng đợi render chung mọi series (lane `render`, mỗi lúc một tập) và cách chạy lệnh render của series.
- `studio/renderq.py`: gọi tập bằng `series:epNN` (`add`, `remove`, `pending`, `failed`, `current`).
- `render_queue.py`: vòng chạy (nhường máy, chờ đĩa trống, nhận việc).
- Dữ liệu: bảng `tasks` trong `C:\Users\as\tdk_work\chill.db`, mỗi lần đổi trạng thái ghi vào `audit_events`.

## Hành vi
- Máy tắt hoặc đóng cửa sổ giữa chừng: việc trở lại hàng đợi, không tính là một lần hỏng.
- Hỏng 3 lần: vào dead-letter và mở một sự cố; thêm lại vào hàng đợi thì sự cố đóng.
- Tập đã đăng bị bỏ khỏi hàng đợi. Đã có video full thì không render lại.

## Lệnh render của series
Khai ở `series.json` ("render"), nhận `epNN`, thoát mã khác 0 khi lỗi. Nhật ký: `tdk_work/run_<series>_<ep>.log`.
In `TIEN_DO <phần trăm> <việc đang làm>` để văn phòng hiện tiến độ. Chỉ tạo `output/epNN_FULL.mp4` khi video đã hoàn chỉnh.

## Kiểm tra
`python -m unittest tests.test_render tests.test_office` (render dùng lệnh giả).
