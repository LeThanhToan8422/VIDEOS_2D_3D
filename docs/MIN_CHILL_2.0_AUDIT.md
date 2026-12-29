# MIN CHILL 2.0 – Audit (Phase 0)

Ngày 29/12/2026. Đối chiếu với `MIN_CHILL_2.0_SPEC_FOR_CLAUDE.md`.

**Đã làm:** đọc mã, cấu trúc repo, workflow GitHub Actions, sổ đăng trên `origin/master`, công cụ và tài nguyên máy. Không đọc nội dung `secrets/`.
**Chưa làm:** chưa chạy thử đăng bài (kể cả mô phỏng), chưa tiêm lỗi, chưa thử khôi phục từ sao lưu. Chỗ nào ghi "chưa kiểm" là chưa có bằng chứng.

## 1. Tình trạng lúc audit
- Phần chạy trên máy **đã dừng** theo yêu cầu; tự mở khi bật máy đã tắt (file chuyển sang `C:\Users\as\tdk_work\vanphong_duongtang.bat.tam_tat`).
- **GitHub Actions `publish-tdk` vẫn chạy mỗi ngày** và sẽ tiếp tục đăng ep07–ep09 đã nằm trên kho.
- Thay đổi ngày 29/12 (họp, nghiên cứu, tự dựng tập, sàn điểm, hạn mức, sửa tải lên) được commit cùng bản audit này. Phần tự xoá video đã đăng đã **tắt** (R2).

## 2. Kiến trúc hiện tại
```
control.py (1 tiến trình, nhiều luồng: render watchdog, giữ máy thức, tự đăng, Sếp, biên kịch, họp, tự dựng, dọn đĩa)
   ├─ render_queue.py → run_ep.py → build.py (engine/, pycairo) → ffmpeg
   ├─ Claude Code CLI (writer, visual, boss, meeting, weekly)
   ├─ VieNeu TTS (venv riêng)
   └─ office3d.html (giao diện, 127.0.0.1 + token)
publish.py push → GitHub Release công khai → GitHub Actions publish.py run → YouTube API, Buffer (FB, TikTok)
Trạng thái: file JSON trong series/*/publish (git) và file trong C:\Users\as\tdk_work
```
Quy mô: engine ~3.100 dòng, tools Tây Du Ký ~4.400, What If ~1.600. Máy: 12 luồng CPU, 16 GB RAM, D trống 15 GB, C trống 19 GB. Có docker, sqlite, ffmpeg, git; không có PostgreSQL, Redis, gh.

## 3. Bản đồ tính năng
| Khâu | Trạng thái | Bằng chứng / ghi chú |
|---|---|---|
| Render tập 1–20, ghép full và Shorts | Đang hoạt động | ep01–ep09 đã ra video; hàng chờ chạy tới ep10 |
| Chạy tiếp sau khi tắt ngang (giữ khung, watchdog) | Đang hoạt động | chỉ trong phạm vi máy đang bật |
| Đăng YouTube/Facebook/TikTok theo lịch | Đang hoạt động | ep01–ep06 đã hẹn hoặc đăng |
| Tự dựng tập từ kịch bản mới | Đang thử | 1 tập thử qua đủ 8 cảnh trong ~9 phút (giọng + 1 khung mỗi cảnh); **chưa xem hình, chưa render trọn** |
| Kiểm máy + Claude xem hình, sàn 7/10 | Đang hoạt động / sàn mới thêm | sàn chưa được chạy với một video thật |
| Họp hằng ngày, tìm kênh, tiêu đề, xét hướng | Đang thử | chạy thật 2 lần; tiêu đề chưa có hiệu lực trên GitHub |
| Tự nghỉ khi Claude hết hạn mức | Đang thử | mới thử nhận dạng thông báo |
| Xoá video đã đăng khỏi máy | Đang thử | chạy thử: chưa có gì đủ điều kiện |
| Analytics | Một phần | view theo ngày; không có retention |
| Phản hồi khán giả | Chưa có | |
| Series What If | Chưa hoàn thiện | 5 full + 19 Shorts trên máy, chưa đạt duyệt, chưa nối đăng |
| Engineer tự sửa mã | Chưa có | |
| Database, state machine, job queue có lease | Chưa có | |
| Test tự động | Chưa có | không có unit/integration test (`test_motion.py` là thử chuyển động) |
| Sao lưu | Một phần | `sao_luu.py` chỉ gói giọng và ảnh nền; chạy tay; chưa thử khôi phục |
| Cảnh báo | Một phần | chỉ GitHub issue khi kho sắp hết và thư khi workflow lỗi |

## 4. Rủi ro (xếp theo mức)
| # | Rủi ro | Mức |
|---|---|---|
| R1 | **Đăng trùng.** `publish.py run` ghi mọi lỗi (kể cả timeout sau khi nền tảng đã nhận) thành `error`, lượt sau gửi lại mà không đối chiếu. Không có trạng thái `UNKNOWN`. Job CI chết giữa lúc đăng và lúc lưu sổ cũng gây trùng. | Cao |
| R2 | **Mất master.** Video ep01–ep06 không còn trên máy; bản duy nhất ta giữ là GitHub Release công khai. Đặc tả §15 cấm xoá bản duy nhất và không coi Git là kho master. `cleanup.py` (thêm hôm nay) xoá bản máy sau khi đăng, chỉ kiểm kích thước, không checksum: **trái đặc tả**. | Cao |
| R3 | **Upload hỏng không bị phát hiện** (đã xảy ra: ep08 full ở trạng thái `starter`). Đã sửa và tải lại, 39/39 file khớp kích thước; phần sửa chưa commit. | Cao, đã xử lý một phần |
| R4 | Trạng thái nằm rải ở nhiều file JSON/txt, nhiều luồng cùng ghi, phần lớn ghi đè trực tiếp, không khoá. Hai phía (máy và CI) cùng đẩy lên một nhánh. | Cao |
| R5 | Watchdog, Sếp, cảnh báo nằm trong chính tiến trình được giám sát; máy tắt thì không ai biết. | Cao |
| R6 | Một nhà cung cấp Claude cho viết, duyệt, họp, Sếp; không theo dõi chi phí, không có trần ngân sách. | Trung bình |
| R7 | Sếp có thể cho đăng video 7.0–7.99 ("đăng nguyên trạng"); đặc tả §12.2 mặc định `REVISION_REQUIRED`. Hard gate về bản quyền, chính sách, thông tin riêng tư chưa có. | Trung bình |
| R8 | Kết quả tìm web và tên kênh ngoài đi vào prompt họp rồi vào kho bài học của biên kịch. Công cụ đã giới hạn (chỉ WebSearch hoặc không có), nhưng nội dung chưa được gắn nhãn nguồn/độ tin cậy. | Trung bình |
| R9 | Đĩa: D 15 GB, mỗi tập 1–2 GB. | Trung bình |
| R10 | Khoá đăng nhập lưu dạng file thường trong `secrets/` (đã gitignore); chưa có quy trình thu hồi. | Thấp–trung bình |

## 5. Phần nên giữ
`engine/`, các cảnh đã dựng và thiết kế đã duyệt; `run_ep.py` (đã chạy tiếp được, kiểm từng bước); `finalize_ep.py`, `epsplit.py`; kiểm máy trong `autopub.py`; `publish.py` (làm lõi cho adapter từng nền tảng); `office3d.html` (làm dashboard); `guard.py` (nhường máy); `meeting.py`, `auto_build.py`, `quota.py` (chuyển thành worker dùng hàng đợi mới).

## 6. Khoảng cách so với đặc tả và kế hoạch
Chọn công nghệ: **SQLite (chế độ WAL) làm database và hàng đợi có lease**, thay vì PostgreSQL + Redis. Lý do: một máy, một người dùng, máy vốn thiếu RAM khi render; không thêm dịch vụ phải trông. Đổi sang PostgreSQL sau này nếu có nhiều máy.

| Phase | Việc chính | Xong khi |
|---|---|---|
| 1. Foundation | `chill.db` + migration; state machine cho tập, job, bài đăng; hàng đợi có lease, retry, dead-letter; audit log; cấu hình có version (lịch họp, giờ đăng, ngưỡng điểm, kho 14 tập, hạn mức); health check; nạp trạng thái cũ vào database mà không xoá file cũ; unit test | Tắt ngang rồi bật lại không mất, không chạy trùng job |
| 2. Sản xuất và phát hành tin cậy | R1 (đối chiếu trước khi gửi lại, `UNKNOWN`), checksum và asset registry, pipeline một tập từ đầu tới cuối, hard gate, xác minh sau đăng, cảnh báo | Một tập thử đi hết pipeline; mô phỏng timeout không tạo bài trùng |
| 3. Claude CEO | hợp đồng và schema cho từng vai, Decision Log, họp 09:00, review sự cố, backlog 14 tập, đánh giá series hằng tuần | CEO đọc trạng thái thật từ database và ghi quyết định |
| 4. Analytics và học | snapshot theo mốc, metric thiếu khác 0, retention nếu có quyền, bộ nhớ có nguồn và độ tin cậy, Growth Lab, chi phí | Một review tuần tạo được thử nghiệm truy vết được |
| 5. Tự sửa chữa | Engineer trên nhánh riêng, test hồi quy, review độc lập, rollback | Mô phỏng một lỗi: có patch, test, review; gate trượt thì không deploy |
| 6. Tối ưu, mở rộng | chi phí, What If (phân loại theo §34), series mới | |

Nguyên tắc chuyển đổi: chạy database song song với file cũ, so khớp, rồi mới đổi nguồn sự thật; mỗi phase một nhánh git; không xoá file trạng thái cũ.

## 7. Chỗ đặc tả khác với quyết định đang áp dụng
1. **Xoá video đã đăng** (người dùng đồng ý sáng 29/12) trái §15: đề xuất tắt `cleanup.py` cho tới khi có kho sao lưu và checksum.
2. **Kỹ sư tự sửa mã** (§24) được đặc tả yêu cầu; trước đó chưa được đồng ý. Coi như thuộc Phase 5 với đúng các giới hạn ở §24.
3. **Ngưỡng 8.0** trùng; riêng dải 7.0–7.99 đặc tả chặt hơn (không tự đăng).
4. **Cuộc họp** đang là "từ 9 giờ": khớp §8.

## 8. Cần người chủ cung cấp (không chặn Phase 1)
- Một nơi sao lưu master ngoài máy (ổ rời, NAS hoặc kho đám mây riêng).
- Bot Telegram hoặc kênh Discord để nhận cảnh báo.
- Đăng nhập cấp quyền YouTube Analytics.
- Trần ngân sách/hạn mức Claude mỗi ngày.
