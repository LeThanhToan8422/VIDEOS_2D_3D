# MIN CHILL 2.1 – Định nghĩa vận hành (đặc tả 2.1 §2, §5)

| Từ | Nghĩa trong hệ thống |
|---|---|
| P1 / P2 / P3 | P1: ảnh hưởng người xem hoặc chặn dây chuyền, hạn 2–3 ngày, làm trước. P2: cải tiến rõ lợi ích, hạn 3–7 ngày. P3: dọn dẹp. Sự cố và tập không đạt luôn đứng trước P1. |
| Việc họp giao "thử 2 lần" | TỔNG 2 lần làm, sau đó KẸT. |
| Việc trong hàng đợi | TỔNG `queue.max_attempts` lần (3) cho lỗi tạm thời / chưa rõ, chờ 30 s × 2ⁿ (±20%, trần 1 giờ). Khoá hỏng và đầu vào sai: 1 lần. Hết hạn mức: chờ, không tính lần. Đăng bài lỗi không rõ: không tự chạy lại, đối chiếu trước. |
| Mức sự cố | 1: dữ liệu / an toàn, họp ngay. 2: chặn dây chuyền hoặc cần đăng nhập lại. 3: theo dõi. |
| "Đo sau 9 ngày" | Chỉ cho việc họp giao: so trung vị view Short YouTube lúc 48 giờ tuổi, 7 ngày trước và sau ngày xong (giờ VN). Bản full đo riêng ở mục tiêu `goal.full_views_7d`. |
| Đạt | Hard gate (file, tiếng, khung, đen/im, riêng tư, nguồn tài sản) không bù được bằng điểm. Điểm nội dung ≥ 8; Sếp được cho đăng 7,0–7,99 không lỗi nặng (luật chủ kênh). Mỗi báo cáo ghi mã phiên bản tiêu chí. |
| Tự gộp | Thấp (tài liệu, test, giao diện xem): test đạt. Vừa (mã dựng, điều phối): thêm staging và toàn bộ test. Cao (đăng bài, database, hàng đợi, sao lưu, khoá, điều khiển máy, workflow): Claude CEO đọc diff, từ chối thì KẸT. Vùng cấm (`core/repair.py` PROTECTED): người sửa mã không đụng được. Sau gộp 24 giờ: lỗi do mã xuất hiện thì tự quay lui. |
| Sao lưu | Đạt khi diễn tập khôi phục đạt: manifest đủ, checksum khớp, database mở lại được. RPO 24 giờ. RTO: chép `db/chill-<ngày>.db` về `tdk_work/chill.db`, video về `series/`, mã lấy từ GitHub; ước chừng dưới 1 giờ, chưa đo. |
| Bài đã đăng | Có mã bài trên nền tảng và đã đối chiếu; mỗi nền tảng một trạng thái. |
| Vòng đầy đủ | Chỉ bật khi `python -m core.cli golive` đạt hết; bật theo canary một tập trước. |
| Họp nào tốn lượt Claude | Họp sáng, họp đột xuất vận hành: không. Họp nghiên cứu, đánh giá tuần, đánh giá tháng: có. |
| Tiến bộ | Chỉ tính theo `core/scorecard.py` (số đo từ database). Nhận xét của Claude không phải bằng chứng. |

Cảnh báo ngoài máy render: `watch.yml` ghi `series/watch.json`; không dùng Telegram / email (chủ kênh chọn).
