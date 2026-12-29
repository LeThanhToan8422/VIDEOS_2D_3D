# MIN CHILL 2.0 – Phần đăng bài viết lại (Phase 2, mục R1), 2026-12-29

## Cấu trúc
| File | Việc |
|---|---|
| `core/publishing/channel.py` | Cấu hình kênh, series, danh sách bài, lịch theo ngày |
| `core/publishing/engine.py` | Gửi một bài không trùng; lượt đăng; lưu sổ lên git |
| `core/publishing/youtube.py`, `buffer.py` | Đối chiếu, gửi, kiểm tra từng nền tảng |
| `core/publishing/media.py` | Video trên GitHub Release |
| `series/kenh.json` | Cấu hình kênh (trước đây viết cứng trong code) |
| `series/tay_du_ky/tools/publish.py` | Chỉ còn lệnh và tên hàm cho các công cụ khác |

Sổ đăng vẫn là `series/<mã>/publish/state.json` vì máy đăng là GitHub Actions, không đọc được database ở máy nhà. `python -m core.cli import` soi sổ này vào database.

## Cách chống đăng trùng
1. Trước khi gửi, hỏi nền tảng xem bài đã có chưa (YouTube theo tiêu đề, Buffer theo nội dung bài). Không hỏi được thì không gửi.
2. Ghi `submitting` vào sổ, commit và push. Push hỏng thì không gửi.
3. Gửi. Bị từ chối rõ ràng: `error`, lượt sau gửi lại. Không rõ (timeout, lỗi máy chủ, máy chết): `unknown`.
4. Bài `unknown`: hỏi lại nền tảng; thấy thì ghi nhận, không thấy và đã quá 120 phút mới gửi lại. Tối đa 3 lần.

Bài chưa xong làm lượt GitHub báo thất bại để có thư.

## Kiểm tra đã chạy
- Lịch đăng (`run`, `run --one-ep`), `plan`, `alert_stock` của bản mới giống hệt bản cũ trên dữ liệu thật.
- Đối chiếu chỉ đọc: 81/81 bài trong sổ được tìm thấy trên nền tảng với đúng ID.
- `python -m unittest tests.test_publishing tests.test_core`: qua. Gồm mất trả lời sau khi đã tạo bài, máy chết sau khi gửi, đổi tiêu đề, không hỏi được, không lưu được sổ, đẩy sổ qua repo git thật.
- Test git phát hiện lỗi: `git add series/*/publish` gọi từ Python không bung dấu `*`. Đã sửa.

## Chưa kiểm chứng
- Chưa gửi thật bài nào bằng code mới; bước push giữa lượt trên GitHub Actions chưa chạy thật.
- Đã gộp vào `master` ngày 2026-12-29; lượt chạy thử (`go=false`) trên GitHub thành công.

## Giới hạn còn lại
- Nếu ai sửa tiêu đề/nội dung bài ngay trên nền tảng, bài `unknown` đó có thể không được nhận ra.
- Chạy `--go` ở máy nhà bị chặn; muốn chạy phải thêm `--local` và tự đẩy sổ.

## Khôi phục
Revert commit của phần này: `publish.py` cũ và workflow cũ trở lại, sổ đăng giữ nguyên định dạng (chỉ thêm hai trạng thái `submitting`, `unknown`).

## Kiểm tra sau đăng (`core/publishing/verify.py`, đặc tả §17.1)
`python -m core.cli verify-posts`: hỏi YouTube và Buffer về mọi bài chưa xác nhận đã công khai. Chỉ đọc nền tảng và sổ đăng; ghi vào database (`PUBLISHED` kèm link, `SCHEDULED`, `UNKNOWN`, `FAILED`) và mở sự cố cho bài có vấn đề: mất khỏi kênh, bị từ chối, quá giờ hẹn hơn 6 giờ chưa lên, riêng tư không có giờ hẹn. Không hỏi được nền tảng thì không đổi gì và mở sự cố.
Trạng thái đã xác minh không bị lệnh `import` ghi đè (migration 003). Vòng `core.cli run` tự gọi mỗi 6 giờ (`publish.verify_every_hours`).

Lượt chạy thật đầu tiên 2026-12-29: 81 bài, 66 đã công khai, 15 đang hẹn, 0 có vấn đề.

Chưa kiểm: thumbnail, mô tả, video có phát được không; bài đã xác nhận công khai rồi bị gỡ; sự cố chưa hiện lên văn phòng.
