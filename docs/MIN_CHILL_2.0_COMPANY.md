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
- Chưa đọc bình luận khán giả, chưa có giữ chân người xem, chưa benchmark Agent, chưa làm Phase 6.
- Công cụ hệ thống cũ (họp, Sếp, biên kịch) vẫn chạy song song khi mở `control.py`.
