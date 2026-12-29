# MIN CHILL 2.0 – Vai trò

Nguồn đúng là `core/agents.py` (`ROSTER`). Cấp A tự làm; cấp B Claude quyết trong luật; không vai nào có việc cấp C (khoá, thanh toán, xoá gốc).

| Vai | Tên | Làm | Thực hiện bởi |
|---|---|---|---|
| CEO | Sếp Claude | quyết, duyệt, lên lịch | `ceo.py` (theo luật), `strategy.py` (Claude, đã bật) |
| Nghiên cứu | Minh | chủ đề, xu hướng | công cụ hệ thống cũ |
| Biên kịch | An | viết, sửa kịch bản | công cụ hệ thống cũ |
| Sản xuất | Khôi | dựng, giọng, render | `auto_build.py`, `render_queue.py` |
| Kiểm duyệt | Thảo | kỹ thuật, nội dung | `qa.py`, `preview.py`, `review.py` |
| Thiết kế | Vy | tiêu đề, ảnh bìa | `thumbs.py`, công cụ hệ thống cũ |
| Kho | Phúc | tài sản, sao lưu | `assets.py`, `backup.py` |
| Phát hành | Long | đăng, xác minh | `publishing/` |
| Phân tích | Linh | số liệu, báo cáo | `analytics.py`, `community.py` |
| Kỹ thuật | Engineer | sửa mã trên nhánh | `repair.py` (đã bật), `release.py` |

Đặc tả nêu 15 vai. Tăng trưởng, Tri thức, Khán giả, Chiến lược, Tài chính, An ninh đang là mô-đun (`analytics`, `knowledge`/`memory`, `community`, `strategy`, `budget`, `privacy`), chưa là Agent riêng.
Nghiên cứu và viết kịch bản chạy trong vòng mới qua `research.py` và `write_next.py` (khai ở `series.json`).
