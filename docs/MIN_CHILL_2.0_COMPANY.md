# MIN CHILL 2.0 – Điều hành, số liệu, ngân sách, tự sửa mã (Phase 3–5), 2026-12-29

| File | Việc |
|---|---|
| `core/budget.py` | Đếm mỗi lượt gọi Claude; trần `budget.daily_calls` (chỉ chủ sở hữu đặt) chặn qua `quota.guard` |
| `core/decisions.py`, `core/ceo.py` | Sổ quyết định; Sếp quyết theo luật (không tốn token); họp ngày, xem lại tuần thứ Hai |
| `core/contract.py` | Khuôn kết quả Agent (§5.1) |
| `core/analytics.py` | Số liệu theo ngày và nguồn (thiếu khác 0), xem lại tuần, thí nghiệm tăng trưởng |
| `core/credentials.py` | Khoá YouTube, Buffer, GitHub còn dùng được; luồng đăng còn bật |
| `core/backup.py` | Sao lưu database mỗi ngày (thử mở lại); chép video gốc vào `backup.master_dir` |
| `core/repair.py` | Sửa mã trong worktree riêng; chặn vùng cấm; bắt có test; review độc lập; chỉ để nhánh chờ |
| `core/routines.py` | Việc định kỳ trong vòng `core.cli run` |

Lệnh: `python -m core.cli routines | ceo | meeting | weekly | cost | credentials | repair <mã> --note "..."`

## Đã kiểm
85 test. Chạy thật `routines`, `credentials`, `weekly`, `meeting` ngày 2026-12-29: không sự cố.

## Chưa có hoặc chưa kiểm
- Vòng `core.cli run` đầy đủ chưa bật; chưa tự khởi động cùng máy.
- `repair` tắt (`repair.enabled`), chưa chạy với Claude thật. Không tự merge, deploy, rollback.
- `backup.master_dir` chưa đặt: video gốc chưa có bản sao thứ hai.
- Sếp quyết theo luật, chưa dùng Claude để lập chiến lược. Chưa tự tạo thí nghiệm.
- Bình luận và giữ chân người xem: có mã, chờ đăng nhập lại YouTube (`publish.py auth`) để cấp quyền; sau đó cập nhật secret `YOUTUBE_JSON` trên GitHub và bật YouTube Analytics API.
- Benchmark mới có bộ cho người kiểm hình (`tools/bench_qa.py`, tốn 4 lượt Claude), chưa chạy lần nào. Chưa có bộ cho biên kịch, nghiên cứu, engineer.
- Phase 6 mới có báo cáo tối ưu (`core.cli optimize`); chưa thử nhà cung cấp hay model khác.

## Khán giả, benchmark, tối ưu
| File | Việc |
|---|---|
| `core/community.py` | Đọc và phân loại bình luận (không lưu tên, không trả lời) |
| `core/bench.py` | Chấm Agent bằng bộ việc đã biết đáp án; kém mốc thì `WORSE` |
| `core/optimize.py` | Thời gian render, dung lượng, lượt gọi Claude, Short so với full |
- Công cụ hệ thống cũ (họp, Sếp, biên kịch) vẫn chạy song song khi mở `control.py`.
