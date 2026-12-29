# MIN CHILL 2.0 – Database và hàng đợi (Phase 1)

SQLite chế độ WAL, file `C:\Users\as\tdk_work\chill.db` (ngoài repo; đổi bằng biến `CHILL_DB`).
Chọn SQLite thay PostgreSQL/Redis vì hệ thống chạy trên một máy, máy không có sẵn hai thứ kia, và WAL + `BEGIN IMMEDIATE` đủ để nhiều tiến trình nhận việc không trùng.

## Bảng
`series`, `episodes`, `assets`, `tasks`, `qa_reports`, `publish_jobs`, `agents`, `decisions`, `incidents`, `system_config_versions`, `audit_events` (chỉ ghi thêm, trigger chặn sửa/xoá).
Schema: `core/migrations/001_foundation.sql`. Version lưu ở `PRAGMA user_version`. Migration mới: thêm file `00N_*.sql`; database cũ được sao lưu thành `chill.vN.bak` trước khi nâng.
Đặc tả còn các bảng phân tích, chi phí, thử nghiệm, nguồn nghiên cứu: thêm ở phase dùng tới chúng.

## Trạng thái
Mọi chuyển trạng thái đi qua `core/state.py` và `core/queue.py`, ghi from/to/người/lý do vào `audit_events`.

- Tập: `IDEA → … → PUBLISHED → ANALYZING → COMPLETED`, có `ON_HOLD`, `CANCELLED`, `REJECTED`, `REVISION_REQUIRED`. `APPROVED` cần báo cáo QA qua hard gate và đủ điểm.
- Việc: `QUEUED → RUNNING → SUCCEEDED / RETRY_WAIT / DEAD_LETTER / CANCELLED`. Đặc tả có thêm `CLAIMED` và `FAILED`; ở đây nhận việc là chạy luôn, lỗi thì vào thẳng `RETRY_WAIT` hoặc `DEAD_LETTER` (lý do nằm ở cột `error`).
- Đăng bài: `PLANNED → SCHEDULED / SUBMITTING → PUBLISHED / UNKNOWN / FAILED`. `UNKNOWN` không được quay lại `SUBMITTING`; phải đối chiếu với nền tảng. `SCHEDULED`/`PUBLISHED` cần ID bài.

## Hàng đợi
Lease 900 s, worker gia hạn khi còn sống. Worker chết: việc được thu hồi và chờ lùi dần rồi chạy lại. Việc có tác dụng ra ngoài (`side_effect`) lỗi hoặc đứt giữa chừng thì vào dead-letter, không tự chạy lại. Giới hạn song song theo lane (render = 1). `queue.mode`: RUN / PAUSE / DRAIN.

## Lệnh
```
python -m core.cli import [--checksum]   # soi trạng thái file cũ vào database (chỉ đọc file cũ)
python -m core.cli status
python -m core.cli health
python -m core.cli watchdog              # một lượt: thu hồi việc kẹt, mở/đóng sự cố
python -m core.cli backup <file>
python -m unittest tests.test_core
```

## Bỏ đi / khôi phục
Chưa phần nào của hệ thống cũ đọc database này. Muốn bỏ: xoá `core/`, `tests/` và file `chill.db`.
