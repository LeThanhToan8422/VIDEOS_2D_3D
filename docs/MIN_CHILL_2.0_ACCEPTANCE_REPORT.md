# MIN CHILL 2.0 – Báo cáo nghiệm thu (đặc tả §40), 2026-12-29

**ĐẠT**: có test hoặc đã chạy thật. **MỘT PHẦN**: có mã nhưng thiếu một điều kiện. **CHƯA**: chưa làm.
Chưa được coi hệ thống là "tự động 100%": vòng điều phối đầy đủ chưa bật và chưa có tập nào đi trọn dây chuyền mới (ep10 đang render).

| § | Tiêu chí | Kết quả | Bằng chứng / còn thiếu |
|---|---|---|---|
| A1 | Tự khởi động cùng máy | MỘT PHẦN | `autostart on` đang bật (file trong Startup); chưa khởi động lại máy để thử |
| A2 | Lịch và hàng đợi sống độc lập với terminal | MỘT PHẦN | Render và điều phối ep10 chạy tách; vòng đầy đủ chưa bật |
| A3 | State, lease, timeout, retry, dead-letter | ĐẠT | `test_core`, `test_render` |
| A4 | Worker khởi động lại không mất trạng thái | ĐẠT | `test_killed_worker_job_survives_and_resumes` |
| A5 | Pause / resume / drain | ĐẠT | `queue.mode`, `test_lane_limit_priority_pause` |
| B1 | Kịch bản đã duyệt tự chạy hết pipeline | MỘT PHẦN | Test giả lập một tập đạt; ep10 thật chưa xong |
| B2 | Đủ bản full và Shorts | MỘT PHẦN | Đường cũ đã làm ep01–ep09; đường mới chờ ep10 |
| B3 | Version / checksum cho asset | ĐẠT | `import --checksum`, đầu ra pipeline, `verify-assets` |
| B4 | Checkpoint, resume | ĐẠT | `test_crash_resumes_without_using_an_attempt`; ep10 đã tạm dừng rồi chạy tiếp thật |
| B5 | Báo cáo QA và hard gate | MỘT PHẦN | Gate kỹ thuật, riêng tư, chính sách kịch bản, nguồn file media có test; bản quyền chỉ theo nguồn khai và Claude đọc kịch bản, không đối chiếu hình / tiếng |
| C1 | Adapter báo đúng trạng thái | ĐẠT | `test_publishing`, chạy thật |
| C2 | Không đăng trùng khi timeout / retry | ĐẠT | `test_timeout_after_post_created_is_not_resent` và các ca cạnh |
| C3 | Xác minh bài sau đăng | ĐẠT | `verify-posts` chạy thật, 0 lỗi |
| C4 | Khoá hết hạn được cảnh báo | ĐẠT | `test_credentials_incident_opens_and_closes`, chạy thật |
| D1 | Số liệu có thời điểm và nguồn | ĐẠT | bảng `metrics` |
| D2 | Thiếu khác bằng 0 | ĐẠT (sửa hôm nay) | `test_metrics_missing`; số cũ đã ghi 0 thì không phân biệt lại được |
| D3 | Xem lại tuần tạo kế hoạch hành động | ĐẠT | `core/actions.py` (người phụ trách, hạn, trạng thái), `test_hardening` |
| D4 | Bộ nhớ có nguồn, tin cậy, độ mới, version | MỘT PHẦN | `core/memory.py` có nguồn, tin cậy, version; mới có vài ghi chú, chưa đủ mười nhóm |
| D5 | Thí nghiệm có giả thuyết, baseline, kết luận | MỘT PHẦN | Một thí nghiệm thật đang chạy (Short bỏ 0,7 s đầu, ep07–09 so ep11–12); chưa có kết luận |
| E1 | Engineer làm trên nhánh riêng | ĐẠT | thử trên kho nháp với Claude thật |
| E2 | Bắt có test hồi quy | ĐẠT | `test_failing_test_protected_file_no_test_and_bad_review_are_rejected` |
| E3 | Chạy test / lint / typecheck / security | ĐẠT | `release` chạy quét khoá, biên dịch, lint (tên chưa khai báo), kiểm kiểu khi đụng core/, test |
| E4 | Review độc lập và quyết định CEO | MỘT PHẦN | Có review; dừng ở nhánh chờ |
| E5 | Staging, health check, rollback | ĐẠT | staging trong worktree, mở thử database, `rollback`; `test_hardening` (trên kho nháp) |
| F1 | Không lộ secret | ĐẠT (kiểm theo mẫu) | Quét lịch sử git theo mẫu khoá thường gặp: không thấy; `secrets/` không được track |
| F2 | Quyền kiểm ở backend | ĐẠT | `agents.require` ở duyệt nội dung, quyết định, bài học; `test_hardening` |
| F3 | Audit log | ĐẠT | `test_audit_is_append_only` |
| F4 | Sao lưu và thử khôi phục | MỘT PHẦN | Database có thử mở lại; video đã chép sang Drive, chưa xác nhận tải lên đám mây, Drive gần đầy |
| F5 | Trần ngân sách có hiệu lực | ĐẠT | Trần 120 lượt / ngày, 1500 / tháng, 60 / tập, cảnh báo 80%; trần theo vai có sẵn nhưng chưa đặt; `test_hardening`, `test_remaining` |
| F6 | Agent không tự bỏ qua hard gate | MỘT PHẦN | Hard gate kỹ thuật và riêng tư không vượt được. Chủ kênh giữ luật: Sếp được đăng bản 7.0–7.99 không lỗi nặng (khác §12.2) |
| G1 | Watchdog độc lập | MỘT PHẦN | `watch.yml` trên GitHub đã chạy thật một lần; kiểm tín hiệu máy render có test, gửi tín hiệu thật đã thử, bản kiểm này chạy trên GitHub sau khi push |
| G2 | Cảnh báo ba mức | ĐẠT | văn phòng hiện ba mức kèm việc cần làm; `test_office` |
| G3 | Thử cảnh báo từ đầu tới cuối | MỘT PHẦN | `test_render_and_incident` |
| G4 | Dashboard: kho, hàng đợi, lỗi, lịch đăng, chi phí | MỘT PHẦN | Chi phí mới là số lượt gọi Claude |

Cảnh báo chỉ hiện trên văn phòng (chủ kênh chọn, không dùng Telegram / email).

## Ngoài §40
- §16.1 circuit breaker: Claude và GitHub (bước đóng gói) trong điều phối (`core/breaker.py`); đăng bài nghỉ hết lượt sau 3 lỗi liên tiếp của một nền tảng.
- §25 chấm Agent: engineer 4 ca, người kiểm kịch bản 5, biên kịch 2, nghiên cứu 2, đã chạy thật ngày 2026-12-29, đều đúng (bộ nghiên cứu phải sửa cách chấm: bản đầu coi link trang chủ là bịa nguồn). Bộ nhỏ, chỉ bắt được tụt dốc rõ.
- §24 tự sửa lỗi: đã chạy thật trên repo này một lần (lỗi mở hai bản `run`): engineer sửa trong nhánh riêng, test và review đạt, gộp bằng `release`. Lỗi và lệnh chạy do người vận hành đưa vào; đường tự nhận lỗi từ việc hỏng (`repair.auto`) mới có test giả lập.
- §34 phân loại video What If: đã làm ([REVIEW_BACKLOG](../series/what_if/docs/REVIEW_BACKLOG.md)), xem qua khung hình, chưa nghe tiếng. Không xoá, không đăng.
- §35 đưa bài học vào cấu hình hình / Shorts: ảnh bìa đổi kiểu theo A/B; Short từ ep11 bỏ 0,7 s im ở đầu (luật cố định chọn theo số liệu giữ chân, chưa tự điều chỉnh).
- §49 tài liệu: đã có ARCHITECTURE, OPERATIONS, SECURITY, AGENT_ROLES, INCIDENT_RUNBOOK, ROADMAP.

## Thứ tự làm tiếp
1. ep10: xem khung, đóng gói nếu đạt (đóng B1, B2).
2. Bật vòng đầy đủ và `pipeline.auto_package` (đóng A2); theo dõi lần đầu viết kịch bản và nghiên cứu chạy trong vòng mới.
3. ep11: dựng lại đoạn mở đầu (bản thử đạt 7/10, Bát Giới bị che).
4. Khởi động lại máy một lần để thử A1 (cần người làm).
