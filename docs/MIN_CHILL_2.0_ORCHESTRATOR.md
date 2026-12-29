# MIN CHILL 2.0 – Bộ điều phối, 2026-12-29

`core/orchestrator.py`: mỗi nhịp đọc dữ liệu thật của từng tập và xếp đúng một việc kế tiếp.

dựng (`build`) → render → kiểm kỹ thuật (`qa`) → kiểm nội dung (`review`) → duyệt (`APPROVED`) → đóng gói đăng (`package`)

- Series tham gia khai khối `pipeline` trong `series.json` (mẫu file kịch bản, file báo đã dựng, ba script). Script nhận `epNN`; mã 0 = xong, 75 = để sau (hết hạn mức, không tính lần thử), khác = lỗi.
- Không đụng tập đã đăng, đã hẹn, đang giữ, đã ở kho đăng. Đã có video full thì không dựng/render lại.
- Không qua kiểm: `REVISION_REQUIRED` và một sự cố. Việc báo xong mà không có kết quả: sự cố, không tự lặp.
- `pipeline.auto_package` mặc định **tắt**: duyệt xong thì dừng, không đẩy gì ra ngoài.

```
python -m core.cli plan     # xem sẽ làm gì, không xếp việc
python -m core.cli run      # vòng điều phối (lane ai, publish, cpu); render do render_queue.py
```

## Đã kiểm
51 test (các bước dựng, xem hình, đóng gói dùng hàm giả). `plan` trên dữ liệu thật: ep01–06 xong, ep07–09 ở kho đăng, ep10–20 chờ render.

## Chưa kiểm
Chưa chạy `run` thật; `review.py`, `package.py`, `auto_build.py <ep>` chưa chạy với Claude, giọng đọc, GitHub thật. Văn phòng chưa đọc dữ liệu mới.
