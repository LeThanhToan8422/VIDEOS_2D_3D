# MIN CHILL 2.0 – Vận hành

Chạy mọi lệnh từ thư mục repo, dạng `python -X utf8 -m core.cli <lệnh>`.

## Bật / tắt
| Việc | Lệnh |
|---|---|
| Tự khởi động cùng Windows | `autostart on` / `off` / `autostart` (xem) |
| Vòng điều phối | `run` (một tập: `run --only tay_du_ky:ep10`) |
| Vòng render | `python -X utf8 series/tay_du_ky/tools/render_queue.py` (dừng: tạo file `tdk_work/queue.stop`) |
| Văn phòng chỉ xem | `python -X utf8 series/tay_du_ky/tools/office_view.py` |

Không chạy `control.py` song song: đó là hệ thống cũ, có luồng tự đăng và tự viết riêng.

## Xem tình hình
`status`, `health`, `actions` (việc đang mở), `cost`, `plan` (điều phối sẽ làm gì), `meeting`, `weekly`, `lessons`, `notes`.

## Việc tự chạy khi `run` mở
Mỗi ngày sau giờ họp: nghiên cứu (`research.py`), viết thêm kịch bản khi kho dưới 14 tập (`write_next.py`, model Opus, khoảng 8–30 lượt một tập), tự sửa một việc hỏng nếu `repair.enabled`.
`licenses` kiểm nguồn file media; `bench engineer|script|writer|research` chấm Agent (tốn lượt Claude).

Tín hiệu máy render: việc định kỳ `heartbeat` cập nhật `heartbeat.json` (chỉ có giờ, công khai) trên Release mỗi 6 giờ; quá 36 giờ không đổi thì watchdog trên GitHub ghi cảnh báo. Nghỉ máy dài ngày sẽ thấy cảnh báo này, là đúng.

## Quyền chỉ chủ sở hữu đổi
Ngân sách (`budget.*`), ngưỡng duyệt (`quality.*`), `repair.enabled`, `ceo.use_claude`, `backup.master_dir`.

## Áp bản sửa mã và quay lui
`repair <mã> --note "lỗi"` tạo nhánh chờ. `release <nhánh>` thử ở staging rồi mới gộp, in mốc quay lui. `rollback <mốc>` tạo commit revert.

## Họp
Họp sáng mỗi ngày (`meeting.time`). Họp đột xuất (`core/meetings.py`, kiểm mỗi 10 phút trong vòng `run`) khi có: sự cố mức 1–2, việc hỏng hẳn, việc quá hạn, thí nghiệm có kết luận, Short bật lên hoặc tụt so trung vị. Mỗi chuyện họp một lần; chuyện dồn trong 60 phút gom lại (sự cố mức 1 họp ngay); tối đa 6 lần một ngày, trong đó 3 lần kèm nghiên cứu (tốn lượt Claude). Đổi bằng các khoá `meeting.*`. Biên bản ở thư mục `meetings` cạnh database.

## Chat với Sếp trong văn phòng
Mở http://127.0.0.1:8791 và bấm "Nhắn Sếp" (hoặc thêm `#chat` vào địa chỉ). Sếp chỉ đọc được file trong dự án (không đọc `secrets/`), và chỉ làm được các lệnh trong `core/chat.py`: xem trạng thái, họp, nghiên cứu, xếp / bỏ render, tạm dừng / chạy lại hàng đợi, đóng việc, sửa lỗi trong nhánh riêng rồi gộp. Không đăng, không xoá, không push, không đổi ngân sách. Mỗi vòng trả lời tính một lượt Claude (vai `chat`). Lịch sử ở `boss_chat.json` cạnh database; "Cuộc mới" xoá lịch sử. Người sửa mã không được đụng `core/chat.py` và `office_view.py`.

## Thi hành nghị quyết họp
`core/followup.py` chạy mỗi giờ trong vòng `run` (hoặc `python -m core.cli followup`): mỗi lượt làm một việc các cuộc họp giao, gồm cả `publish/meetings/backlog.md`. Việc sửa mã giao người sửa mã; việc khác giao Sếp làm bằng lệnh công ty. Chỉ ghi XONG khi có bằng chứng; thử 2 lần không được thì ghi KẸT kèm lý do. Mọi biên bản mở đầu bằng tình trạng các việc đã giao. `followup.auto_release` (chỉ chủ kênh đổi, mặc định tắt): bật thì bản sửa đạt test và review được tự gộp vào master trên máy (không push); tắt thì dừng ở nhánh chờ.

## Đo kết quả và vòng điều hành công ty
- `core/outcomes.py`: việc họp giao đã xong được đo sau 9 ngày (view Short lúc 48 giờ tuổi, 7 ngày trước và sau), ghi vào bộ nhớ; kém hẳn thì mở việc xem lại. Ít dữ liệu thì chờ, quá 30 ngày ghi CHƯA ĐỦ DỮ LIỆU.
- Thử nghiệm của họp nghiên cứu (`tu_tap`) được đăng ký thành thí nghiệm, so Short theo số tập.
- Việc trùng từ 60% không giao lại; thứ tự làm: sự cố, rồi P1–P3, rồi hạn.
- `python -m core.cli run --company`: chỉ họp, thi hành, đo, canh; không dựng, không đăng, chạy 1 nhân. Phải tắt trước khi bật vòng đầy đủ (chung một khoá).
- Văn phòng: nút "Biên bản họp" trong khung Sếp (hoặc `#hop`).

## Sáu chỗ hở đã vá (29/12/2026)
- **Tập không đạt** (khung mẫu, kiểm kỹ thuật, kiểm nội dung): sự cố mức 2, họp ngay (không chờ gom), mở việc `meeting:fix:<tập>:<dấu>` cho Kỹ thuật. Chưa có video full thì sửa cảnh; đã có thì không render lại, chỉ sửa để tập sau không bị. Tối đa 3 việc sửa mỗi tập. Chỉ chạy khi vòng đầy đủ (`core.cli run`) đang bật.
- **Việc nội dung** (`core/content.py`): họp nghiên cứu giao cho An (biên kịch) và Vy (ảnh bìa), mỗi người tối đa 3 việc đang mở. An làm ở kịch bản kế tiếp, nghiệm thu khi bản đó đạt và dẫn chứng phải là câu có thật trong kịch bản. Vy làm ở ảnh bìa tập kế tiếp chưa có bìa (chỉ đổi câu móc và biểu cảm). Hai lần không đạt thì KẸT.
- **Báo cáo trước họp** (`core/teamreport.py`): số của từng vai tính từ dữ liệu, đưa vào đề bài họp và biên bản. Lượt họp vẫn là một lượt Claude.
- **Mục tiêu bản full** (`goal.full_views_7d`, mặc định 50, chỉ chủ kênh đổi): Linh, Minh. Chưa đạt thì họp nghiên cứu bắt buộc đề một thay đổi. Trả lời bình luận chưa tự làm.
- **Kết luận thử nghiệm**: ghi vào bộ nhớ (90 ngày) và vào lời dặn biên kịch.

## Lệnh MIN CHILL 2.1
`golive` (điều kiện bật toàn bộ), `restore-drill`, `dead` / `retry-dead <mã> --note`, `review-week`, `review-month`, `scorecard [YYYY-MM]`, `cost`, `manifest series:epNN`, `bench media`, `comments`. Định nghĩa: `MIN_CHILL_2.1_POLICY.md`; thực trạng: `MIN_CHILL_2.1_AUDIT.md`.
