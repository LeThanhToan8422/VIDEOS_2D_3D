# MIN CHILL 2.0 – Báo cáo nghiệm thu (đặc tả §40), 2026-12-29

**ĐẠT**: có test hoặc đã chạy thật. **MỘT PHẦN**: có mã nhưng thiếu một điều kiện. **CHƯA**: chưa làm.
Chưa được coi hệ thống là "tự động 100%": vòng điều phối đầy đủ chưa bật và chưa có tập nào đi trọn dây chuyền mới (ep10 đang render).

| § | Tiêu chí | Kết quả | Bằng chứng / còn thiếu |
|---|---|---|---|
| A1 | Tự khởi động cùng máy | CHƯA | Có `core.cli autostart on`, đang tắt |
| A2 | Lịch và hàng đợi sống độc lập với terminal | MỘT PHẦN | Render và điều phối ep10 chạy tách; vòng đầy đủ chưa bật |
| A3 | State, lease, timeout, retry, dead-letter | ĐẠT | `test_core`, `test_render` |
| A4 | Worker khởi động lại không mất trạng thái | ĐẠT | `test_killed_worker_job_survives_and_resumes` |
| A5 | Pause / resume / drain | ĐẠT | `queue.mode`, `test_lane_limit_priority_pause` |
| B1 | Kịch bản đã duyệt tự chạy hết pipeline | MỘT PHẦN | Test giả lập một tập đạt; ep10 thật chưa xong |
| B2 | Đủ bản full và Shorts | MỘT PHẦN | Đường cũ đã làm ep01–ep09; đường mới chờ ep10 |
| B3 | Version / checksum cho asset | MỘT PHẦN | Đầu ra pipeline và `verify-assets` có; bản nhập cũ chỉ có khi chạy `--checksum` |
| B4 | Checkpoint, resume | ĐẠT | `test_crash_resumes_without_using_an_attempt`; ep10 đã tạm dừng rồi chạy tiếp thật |
| B5 | Báo cáo QA và hard gate | MỘT PHẦN | Gate kỹ thuật có test; gate bản quyền, chính sách, thông tin riêng tư chưa có |
| C1 | Adapter báo đúng trạng thái | ĐẠT | `test_publishing`, chạy thật |
| C2 | Không đăng trùng khi timeout / retry | ĐẠT | `test_timeout_after_post_created_is_not_resent` và các ca cạnh |
| C3 | Xác minh bài sau đăng | ĐẠT | `verify-posts` chạy thật, 0 lỗi |
| C4 | Khoá hết hạn được cảnh báo | ĐẠT | `test_credentials_incident_opens_and_closes`, chạy thật |
| D1 | Số liệu có thời điểm và nguồn | ĐẠT | bảng `metrics` |
| D2 | Thiếu khác bằng 0 | ĐẠT (sửa hôm nay) | `test_metrics_missing`; số cũ đã ghi 0 thì không phân biệt lại được |
| D3 | Xem lại tuần tạo kế hoạch hành động | MỘT PHẦN | Có khuyến nghị; chưa có người phụ trách, hạn, trạng thái |
| D4 | Bộ nhớ có nguồn, tin cậy, độ mới, version | MỘT PHẦN | Bài học có nguồn và số lần lặp; chưa đủ cho mười nhóm ở §20 |
| D5 | Thí nghiệm có giả thuyết, baseline, kết luận | MỘT PHẦN | `test_adopt`, `test_reject`; chưa tạo thí nghiệm thật |
| E1 | Engineer làm trên nhánh riêng | ĐẠT | thử trên kho nháp với Claude thật |
| E2 | Bắt có test hồi quy | ĐẠT | `test_failing_test_protected_file_no_test_and_bad_review_are_rejected` |
| E3 | Chạy test / lint / typecheck / security | MỘT PHẦN | Chỉ chạy test |
| E4 | Review độc lập và quyết định CEO | MỘT PHẦN | Có review; dừng ở nhánh chờ |
| E5 | Staging, health check, rollback | CHƯA | |
| F1 | Không lộ secret | ĐẠT (kiểm theo mẫu) | Quét lịch sử git theo mẫu khoá thường gặp: không thấy; `secrets/` không được track |
| F2 | Quyền kiểm ở backend | MỘT PHẦN | Chỉ lệnh quyết định của CEO kiểm quyền |
| F3 | Audit log | ĐẠT | `test_audit_is_append_only` |
| F4 | Sao lưu và thử khôi phục | MỘT PHẦN | Database có thử mở lại; video đã chép sang Drive, chưa xác nhận tải lên đám mây, Drive gần đầy |
| F5 | Trần ngân sách có hiệu lực | MỘT PHẦN | Trần lượt Claude mỗi ngày; chưa có trần theo tháng, theo tập, theo nhà cung cấp |
| F6 | Agent không tự bỏ qua hard gate | MỘT PHẦN | Hard gate kỹ thuật và riêng tư không vượt được. Chủ kênh giữ luật: Sếp được đăng bản 7.0–7.99 không lỗi nặng (khác §12.2) |
| G1 | Watchdog độc lập | CHƯA | Watchdog nằm trong vòng điều phối; máy tắt thì không ai biết |
| G2 | Cảnh báo ba mức | MỘT PHẦN | Sự cố có mức; văn phòng chưa hiển thị khác nhau |
| G3 | Thử cảnh báo từ đầu tới cuối | MỘT PHẦN | `test_render_and_incident` |
| G4 | Dashboard: kho, hàng đợi, lỗi, lịch đăng, chi phí | MỘT PHẦN | Chi phí mới là số lượt gọi Claude |

Cảnh báo chỉ hiện trên văn phòng (chủ kênh chọn, không dùng Telegram / email).

## Ngoài §40
- §16.1 circuit breaker: chỉ có tạm nghỉ khi Claude hết hạn mức; chưa có cho nhà cung cấp khác.
- §34 phân loại video What If: đã làm ([REVIEW_BACKLOG](../series/what_if/docs/REVIEW_BACKLOG.md)), xem qua khung hình, chưa nghe tiếng. Không xoá, không đăng.
- §35 đưa bài học vào cấu hình hình / Shorts: chưa làm.
- §49 tài liệu: còn thiếu ARCHITECTURE, OPERATIONS, SECURITY, AGENT_ROLES, INCIDENT_RUNBOOK, ROADMAP.

## Thứ tự làm tiếp
1. ep10: xem khung, đóng gói nếu đạt (đóng B1, B2).
2. F6, F2: chặn đường vòng qua hard gate, kiểm quyền ở mọi lệnh ghi.
3. G2, G4, D3: mức cảnh báo, chi phí, kế hoạch hành động trên văn phòng.
4. §34, §35.
5. E3, E5: lint, staging, rollback.
6. §49 tài liệu.
7. A1, A2, G1: bật vòng đầy đủ, tự khởi động, watchdog ngoài (cần chủ kênh cho phép bật).
