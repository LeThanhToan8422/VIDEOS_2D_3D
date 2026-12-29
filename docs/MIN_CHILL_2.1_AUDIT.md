# MIN CHILL 2.1 – Thực trạng và tiến độ

Đối chiếu `MIN_CHILL_2.1_GAP_ANALYSIS_AND_BACKLOG.md` với mã ở commit `af852af` (29/12/2026).
Thang: `CODE_EXISTS` < `UNIT_TESTED` < `INTEGRATION_TESTED` < `E2E_TESTED` < `LIVE_VERIFIED`; ngoài ra `BLOCKED`, `NOT_IMPLEMENTED`.

## 1. Trước khi sửa

| Mục | Trạng thái | Bằng chứng | Còn hở |
|---|---|---|---|
| P0.1 state, lease, audit | INTEGRATION_TESTED | `core/state.py`, `core/queue.py`; `tests/test_core.py` (lease, worker chết, audit chỉ ghi thêm, nhảy trạng thái bị chặn) | Báo cáo kiểm không ghi phiên bản tiêu chí |
| P0.2 không đăng trùng | LIVE_VERIFIED | `core/publishing/engine.py`; `tests/test_publishing.py`; 81 bài PUBLISHED, 6 SCHEDULED trong database | Chưa có test "một nền tảng lỗi, hai nền tảng kia không gửi lại" |
| P0.3 retry / KẸT | UNIT_TESTED | backoff có nhiễu, dead-letter, `retry_dead` | Mọi lỗi thử lại như nhau; lỗi khoá vẫn thử 3 lần; không có lệnh xem / chạy lại dead-letter |
| P0.4 kiểm hai tầng | LIVE_VERIFIED (khung mẫu) | `tools/preview.py`, `core/qa.py`, `tools/review.py`; ep10 bị khung mẫu chặn 3 lần rồi đạt | Không ghi phiên bản tiêu chí; quyền dùng tài sản không nằm trong cửa chặn |
| P0.5 sửa mã | LIVE_VERIFIED (nhánh, test, review, gộp) | `core/repair.py`, `core/release.py`; bản gộp `a677227` | Không phân mức rủi ro; không có CI độc lập; không tự quay lui sau khi gộp |
| P0.6 backup | CODE_EXISTS | `core/backup.py`; `db_backup/chill-2026-12-29.db` | Database không có bản ngoài máy; không manifest; chưa từng thử khôi phục video |
| P0.7 pilot E2E | BLOCKED | ep10 đang render | Máy thiếu RAM do chương trình ngoài (từ 15:12 29/12) |
| P1.1 bình luận | LIVE_VERIFIED (đọc, phân loại) | `core/community.py`; 5 bình luận | Không lọc spam, không soạn trả lời |
| P1.2 analytics | LIVE_VERIFIED (view, giữ chân) | `core/analytics.py`, `tools/analytics.py` | Thời lượng xem, tỉ lệ xem, share, sub có lấy nhưng không vào database |
| P1.3 thử nghiệm | UNIT_TESTED | `analytics.evaluate`; 2 thử nghiệm đang chạy | Không ghi yếu tố nhiễu, độ tin cậy |
| P1.4 bộ nhớ | UNIT_TESTED | `core/memory.py`; 6 ghi chú | Không đánh dấu lỗi thời; không truy được ai đã dùng |
| P1.5 ngân sách | LIVE_VERIFIED (lượt gọi) | `core/budget.py`; 75 lượt ghi trong database | Không có báo cáo theo tập, không ước tính hàng đợi |
| P1.6 watchdog ngoài | LIVE_VERIFIED (một phần) | `.github/workflows/watch.yml`, `core/watch.py` | Chỉ biết máy im; không biết việc kẹt, backup cũ |
| P2.1 cải tiến hằng tháng | NOT_IMPLEMENTED | chỉ có chiến lược tuần `core/strategy.py` | |
| P2.2 benchmark | CODE_EXISTS | `core/agent_bench.py`, 13 ca cho agent | Không có mẫu video lỗi |
| P2.3 nguồn nghiên cứu | CODE_EXISTS | đề bài yêu cầu link và ngày | Không lưu thành bản ghi |
| P2.4 manifest tập | NOT_IMPLEMENTED | chỉ có `publish/manifest.json` (tên và số byte) | |

Kênh cảnh báo: chủ kênh đã chọn chỉ hiện trên văn phòng, không dùng Telegram / email. Giữ nguyên.

## 2. Sau khi triển khai (nhánh `minchill-2.1`)

201+ test và kiểm kiểu qua trên máy. "Chạy thật" chỉ ghi khi có bằng chứng ở môi trường thật; cột này cập nhật sau khi gộp.

| Mục | Đã làm | File | Trạng thái | Còn lại |
|---|---|---|---|---|
| P0.1 | Phiên bản tiêu chí trong báo cáo kiểm | `tools/visual.py`, `tools/review.py` | CODE_EXISTS | Hiện ở lần kiểm kế tiếp |
| P0.2 | Test một nền tảng lỗi không gửi lại nền tảng khác | `tests/test_partial_publish.py` | UNIT_TESTED | |
| P0.3 | Phân loại lỗi; `dead`, `retry-dead` | `core/failures.py`, `core/worker.py` | INTEGRATION_TESTED | |
| P0.4 | Cửa chặn nguồn tài sản; vá lỗi video đen toàn bộ vẫn qua | `core/qa.py` | INTEGRATION_TESTED | Không đối chiếu được bản quyền của hình / tiếng |
| P0.5 | Phân mức rủi ro, CEO duyệt mức cao, canary tự quay lui, CI | `core/release.py`, `core/followup.py`, `.github/workflows/tests.yml` | UNIT_TESTED; CI: CODE_EXISTS | CI chạy lần đầu khi đẩy lên; khoá nhánh trên GitHub cần chủ kho |
| P0.6 | Database ra ngoài máy, manifest, diễn tập khôi phục | `core/backup.py` | INTEGRATION_TESTED | |
| P0.7 | Danh sách golive theo bằng chứng | `core/golive.py` | UNIT_TESTED | **BLOCKED**: ep10 chờ máy đủ RAM |
| P1.1 | Lọc, soạn nháp, giữ lại nhạy cảm; đăng tắt mặc định | `core/replies.py` | UNIT_TESTED | Đăng công khai cần chủ kênh bật `community.auto_reply` |
| P1.2 | Thời lượng xem, % xem, share, sub vào database | `core/analytics.py` | INTEGRATION_TESTED (bản sao dữ liệu thật) | Impressions / CTR: API đang dùng không cấp |
| P1.3 | Chỉ số chặn, độ tin cậy, yếu tố nhiễu | `core/analytics.py` | UNIT_TESTED | |
| P1.4 | Đánh dấu lỗi thời, ghi lần dùng, sự cố và view 48 giờ thành ghi chú | `core/memory.py`, `core/learning.py` | UNIT_TESTED | |
| P1.5 | Báo cáo chi phí, ước tính hàng đợi | `core/costs.py` | INTEGRATION_TESTED | Không quy ra tiền được |
| P1.6 | Tín hiệu mang việc kẹt, sự cố, backup | `core/heartbeat.py`, `core/watch.py` | UNIT_TESTED | Cần đẩy mã để GitHub dùng |
| P2.1 | Đánh giá tuần, tháng; tìm công nghệ mới; bảng điểm tiến bộ | `core/reviews.py`, `core/scorecard.py` | UNIT_TESTED | |
| P2.2 | 7 mẫu video lỗi cho cửa chặn | `core/media_bench.py` | INTEGRATION_TESTED (ffmpeg thật) | Chưa có mẫu kịch bản / thumbnail lỗi ngoài bộ chấm agent |
| P2.3 | Nhận định nghiên cứu có link thành giả thuyết trong bộ nhớ | `core/memory.py` | UNIT_TESTED | |
| P2.4 | Manifest mỗi tập | `core/epmanifest.py` | CODE_EXISTS | |

### Quay lui
`git revert -m 1 <commit gộp>` rồi chạy lại `run`. Migration 008 chỉ thêm bảng, mã cũ chạy được với schema mới. Bản sao database trước khi nâng nằm cạnh `chill.db`.

## 3. Xác minh trên môi trường thật sau khi gộp (29/12/2026, bản gộp `a6aa4d0`)

Mục không có trong bảng này giữ nguyên trạng thái ở mục 2.

| Mục | Trạng thái | Bằng chứng |
|---|---|---|
| P0.4 cửa chặn video | LIVE_VERIFIED (mẫu lỗi) | `bench media`: mọi mẫu lỗi bị chặn, mẫu tốt qua |
| P0.6 backup, khôi phục | LIVE_VERIFIED | `restore-drill` ĐẠT: 5 video và 1 bản database theo manifest, ghi và đọc lại từ Drive |
| P0.7 golive | LIVE_VERIFIED (lệnh kiểm); pilot vẫn **BLOCKED** | 4/5 điều kiện đạt; ep10 còn đang render |
| P1.1 bình luận | LIVE_VERIFIED (soạn nháp) | 4 nháp, 1 bị giữ lại; không gửi bài nào |
| P1.4 học từ sự cố / số liệu | LIVE_VERIFIED (chạy định kỳ) | routine `learning` chạy trong vòng công ty |
| P1.5 chi phí | LIVE_VERIFIED | `cost`: lượt gọi theo vai, giờ render, hàng đợi |
| P2.1 đánh giá tuần, tháng | LIVE_VERIFIED (lần đầu) | `meetings/2026-12-29_tuan.md`, `_thang.md`; 3 việc tuần và 1 việc tháng đã giao. Việc có xong và có hiệu quả hay không: CHƯA biết |
| P2.1 tìm công nghệ mới | LIVE_VERIFIED (là giả thuyết) | Radar chỉ đọc bản tóm tắt tìm kiếm. Riêng mốc YouTube 01/02/2027 đã mở trang trợ giúp Google kiểm và ghi vào bộ nhớ |
| Tiến bộ theo tháng | CHƯA CHỨNG MINH | bảng điểm 0 tốt hơn, 0 kém hơn, 9 chưa đủ số |
