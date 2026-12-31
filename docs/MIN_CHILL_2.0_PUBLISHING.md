# MIN CHILL 2.0 – Phần đăng bài viết lại (Phase 2, mục R1), 2026-12-29

## Cấu trúc
| File | Việc |
|---|---|
| `core/publishing/channel.py` | Cấu hình kênh, series, danh sách bài, lịch theo ngày |
| `core/publishing/engine.py` | Gửi một bài không trùng; lượt đăng; lưu sổ lên git |
| `core/publishing/youtube.py`, `buffer.py` | Đối chiếu, gửi, kiểm tra từng nền tảng |
| `core/publishing/media.py` | Video trên GitHub Release |
| `series/kenh.json` | Cấu hình kênh (trước đây viết cứng trong code) |
| `studio/publish.py` | Lệnh đăng |

Sổ đăng vẫn là `series/<mã>/publish/state.json` vì máy đăng là GitHub Actions, không đọc được database ở máy nhà. `python -m core.cli import` soi sổ này vào database.

## Cách chống đăng trùng
1. Trước khi gửi, hỏi nền tảng xem bài đã có chưa (YouTube theo tiêu đề, Buffer theo nội dung bài). Không hỏi được thì không gửi.
2. Ghi `submitting` vào sổ, commit và push. Push hỏng thì không gửi.
3. Gửi. Bị từ chối rõ ràng: `error`, lượt sau gửi lại. Không rõ (timeout, lỗi máy chủ, máy chết): `unknown`.
4. Bài `unknown`: hỏi lại nền tảng; thấy thì ghi nhận, không thấy và đã quá 120 phút mới gửi lại. Tối đa 3 lần.

Bài chưa xong làm lượt GitHub báo thất bại để có thư.

## Kiểm tra
`python -m unittest tests.test_publishing tests.test_core`: mất trả lời sau khi đã tạo bài, máy chết sau khi gửi, đổi tiêu đề, không hỏi được, không lưu được sổ, đẩy sổ qua repo git thật.

## Chưa kiểm chứng
Workflow `publish` đang tắt; chưa đăng bài nào của hai series hiện có.

## Giới hạn còn lại
- Nếu ai sửa tiêu đề/nội dung bài ngay trên nền tảng, bài `unknown` đó có thể không được nhận ra.
- Chạy `--go` ở máy nhà bị chặn; muốn chạy phải thêm `--local` và tự đẩy sổ.

## Khôi phục
Sổ đăng ở `series/<mã>/publish/state.json`, lịch sử giữ trong git.

## Kiểm tra sau đăng (`core/publishing/verify.py`, đặc tả §17.1)
`python -m core.cli verify-posts`: hỏi YouTube và Buffer về mọi bài chưa xác nhận đã công khai. Chỉ đọc nền tảng và sổ đăng; ghi vào database (`PUBLISHED` kèm link, `SCHEDULED`, `UNKNOWN`, `FAILED`) và mở sự cố cho bài có vấn đề: mất khỏi kênh, bị từ chối, quá giờ hẹn hơn 6 giờ chưa lên, riêng tư không có giờ hẹn. Không hỏi được nền tảng thì không đổi gì và mở sự cố.
Trạng thái đã xác minh không bị lệnh `import` ghi đè (migration 003). Vòng `core.cli run` tự gọi mỗi 6 giờ (`publish.verify_every_hours`).

Chưa kiểm: thumbnail, mô tả, video có phát được không; bài đã xác nhận công khai rồi bị gỡ; sự cố chỉ xem được qua dòng lệnh.
