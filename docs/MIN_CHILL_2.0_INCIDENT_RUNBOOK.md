# MIN CHILL 2.0 – Xử lý sự cố

Sự cố xem bằng `python -m core.cli status`, mức KHẨN (1–2), Cảnh báo (3), Nhắc (4). Mỗi đối tượng một sự cố mở, tự đóng khi hết.

| Sự cố | Hệ thống tự làm | Người / phiên Claude làm |
|---|---|---|
| Render tạm dừng vì RAM, CPU | chờ máy rảnh rồi chạy tiếp | đóng bớt chương trình |
| Việc hỏng hẳn (dead-letter) | Sếp chạy lại một lần nếu an toàn | đọc `error`, sửa mã |
| Bài `UNKNOWN` / `FAILED` | đối chiếu nền tảng, không đăng lại khi chưa rõ | xem `verify-posts` |
| Nhà cung cấp lỗi liên tiếp | nghỉ 10 phút, gấp đôi, tối đa 6 giờ | xem hạn mức, khoá |
| Sắp chạm trần lượt Claude | cảnh báo ở 80%, chặn ở trần | chủ sở hữu đổi `budget.*` |
| Khoá hết hạn | mở sự cố | đăng nhập lại |
| Ổ gần đầy | mở sự cố | dọn khung tạm của tập đã có video |
| Nơi sao lưu hết chỗ | mở sự cố, không xoá gì | thêm dung lượng |
| GitHub: hết bài đã hẹn | `watch.yml` ghi `series/watch.json` | kiểm workflow `publish` |
| Database hỏng | mở sự cố KHẨN | tắt vòng, chép bản mới nhất trong `tdk_work/db_backup` đè lên `chill.db` |
| Bản sửa mã gây lỗi | — | `rollback <mốc>` |
| Nghi lộ khoá | — | làm theo [MIN_CHILL_2.0_SECURITY.md](MIN_CHILL_2.0_SECURITY.md) |
