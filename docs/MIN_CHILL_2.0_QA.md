# MIN CHILL 2.0 – Kiểm tra kỹ thuật và đối chiếu asset, 2026-12-29

## Hard gate kỹ thuật (`core/qa.py`, đặc tả §12.1)
Chặn: file hỏng hoặc lỗi giải mã, thiếu hình/tiếng, sai khung/codec/fps, dài ngoài giới hạn, đen hình ≥3 s giữa video (chủ kênh duyệt nâng từ 2 s ngày 2026-12-29: đoạn chớp rồi tối 2,3 s là chuyển cảnh cố ý), im lặng ≥8 s, tiếng trung bình dưới -35 dB.
Cảnh báo: im lặng ≥4 s, đứng hình ≥10 s, tiếng chạm đỉnh.
Ngưỡng ở cấu hình `qa.limits` (chỉ chủ sở hữu đổi). Mỗi báo cáo ghi checksum từng file vào `qa_reports`.
Duyệt (`APPROVED`) cần: báo cáo mới nhất của mỗi người kiểm đều qua gate, và có điểm ≥ `quality.pass`.

## Đối chiếu asset (`core/assets.py`)
So SHA-256 file trên máy với digest của GitHub Release. Lệch hoặc mất thì mở sự cố.
Lượt chạy ngày 2026-12-29: 12 khớp, 0 lệch, 0 mất, 27 chỉ còn trên Release, 23 (What If) chỉ có một bản trên máy.

## Tự chạy (`core/pipeline.py`)
- Render xong một tập: hàng đợi render xếp việc `qa` (lane `cpu`) và chạy trước tập kế. Không đạt thì mở sự cố.
- `publish.py push`: chỉ đẩy tập có báo cáo đạt và đúng checksum bản đang có; video đã đổi thì kiểm lại.

## Lệnh
```
python -m core.cli import
python -m core.cli qa [episode_id]
python -m core.cli verify-assets
```

## Chưa có
- Đối chiếu asset chưa tự chạy định kỳ.
- Chưa kiểm phụ đề, nội dung theo kịch bản, đồng bộ tiếng–hình.
- Chưa có nơi sao lưu master.
