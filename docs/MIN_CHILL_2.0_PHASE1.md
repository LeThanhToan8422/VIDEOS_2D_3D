# MIN CHILL 2.0 – Báo cáo Phase 1 (Foundation), 2026-12-29

## Đã làm
| File | Nội dung |
|---|---|
| `core/db.py`, `core/migrations/` | SQLite WAL, migration có version, sao lưu, audit, sự cố |
| `core/state.py` | State machine tập và bài đăng |
| `core/queue.py`, `core/worker.py` | Hàng đợi lease, idempotency, retry, dead-letter |
| `core/config.py` | Cấu hình có version, rollback; khoá chỉ chủ sở hữu đổi được |
| `core/agents.py` | Danh bạ vai trò và quyền |
| `core/health.py`, `core/watchdog.py` | Health check và một lượt canh |
| `core/importer.py`, `core/cli.py` | Nạp trạng thái cũ (chỉ đọc) và lệnh vận hành |
| `tests/test_core.py` | 14 test |

Không sửa file nào của hệ thống cũ. Database: xem `MIN_CHILL_2.0_DATABASE.md`.

## Kết quả kiểm tra
- `python -m unittest tests.test_core`: 14/14 qua (lặp nhiều lượt).
  Gồm: 4 tiến trình giành 60 việc, không việc nào bị nhận hai lần; giết worker đang chạy, việc còn nguyên và được worker mới nhận lại; việc đăng bài lỗi không tự chạy lại.
- Lỗi test phát hiện trong lúc làm: việc thu hồi từ worker chết được chạy lại ngay, không lùi dần. Đã sửa.
- Nạp dữ liệu thật hai lần: cả hai lần 2 series, 30 tập, 81 bài, 62 asset (35 còn trên máy, có checksum).
- `health` và `watchdog` trên dữ liệu thật: mọi mục đạt; đĩa còn 16 GB.

## Điều kiện thoát Phase 1
Không mất trạng thái việc, không có hai worker cùng giữ một việc, khởi động lại chạy tiếp: **đạt ở mức module, bằng test**. Chưa đạt ở mức hệ thống, vì hệ thống cũ chưa dùng hàng đợi mới.

## Chưa làm / còn là khung
- `render_queue.py`, `control.py`, `publish.py` vẫn dùng file JSON; database chỉ là bản soi, phải chạy `import` mới cập nhật.
- `worker.py` chưa có handler thật nào.
- `watchdog` chưa được đặt lịch chạy.
- `decisions`, `qa_reports` chưa có ai ghi.

## Điểm cần biết khi đọc dữ liệu
- Tập có ngày đăng đã qua được ghi `PUBLISHED` theo sổ cũ, nhưng 81 bài đều ghi `SCHEDULED`: chưa đối chiếu với YouTube/Facebook/TikTok nên không tự ghi là đã đăng.
- ep01–ep06 không còn file trên máy, chỉ còn trên GitHub Release (rủi ro R2 trong bản audit), chưa có checksum.
- Rủi ro R1 (đăng trùng khi timeout) **vẫn còn** trong `publish.py`; việc đăng trên GitHub vẫn đang chạy. Sửa ở Phase 2.

## Bước tiếp (Phase 2)
Đối chiếu trước khi đăng lại (R1), kho master có checksum và bản sao lưu, chuyển render sang hàng đợi mới, đặt lịch watchdog.

## Cần chủ kênh
Chỗ sao lưu master (ổ ngoài hoặc dịch vụ lưu trữ). Chưa chặn việc bắt đầu Phase 2.
