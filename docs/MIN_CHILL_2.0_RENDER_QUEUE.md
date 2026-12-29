# MIN CHILL 2.0 – Render chạy trên hàng đợi mới, 2026-12-29

## Cấu trúc
- `core/render.py`: hàng đợi render chung mọi series (lane `render`, mỗi lúc một tập) và cách chạy lệnh render của series.
- `series/tay_du_ky/tools/renderq.py`: giữ tên hàm cũ (`add`, `remove`, `pending`, `failed`, `current`), nên điều khiển, bảng tiến độ, tự dựng tập không phải sửa.
- `render_queue.py`: vòng chạy (nhường máy, chờ đĩa trống, nhận việc).
- Dữ liệu: bảng `tasks` trong `C:\Users\as\tdk_work\chill.db`, mỗi lần đổi trạng thái ghi vào `audit_events`.

## Khác trước
- Máy tắt hoặc đóng cửa sổ giữa chừng: việc trở lại hàng đợi, không tính là một lần hỏng.
- Hỏng 3 lần: vào dead-letter và mở một sự cố; thêm lại vào hàng đợi thì sự cố đóng.
- `run_ep.py` thoát mã 1 khi lỗi (trước đây luôn thoát 0).
- Tập đã đăng bị bỏ khỏi hàng đợi.

## Chuyển dữ liệu
Lần chạy đầu, `render_queue.txt/.done/.failed` được nạp vào database rồi đổi tên thành `*.cu` (không xoá).

## Đã kiểm tra
- `python -m unittest tests.test_render tests.test_publishing tests.test_core`: 34 test qua (render dùng lệnh giả).
- Nạp bản sao hàng đợi thật: 11 tập ep10–ep20, đúng thứ tự.

## Chưa kiểm chứng
Chưa render thật tập nào qua hàng đợi mới, chưa bật lại hệ thống.

## Quay lại bản cũ
Revert commit này rồi đổi tên các file `*.cu` về tên cũ.
