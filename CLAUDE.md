# VIDEOS_2D_3D – hướng dẫn cho Claude

Xem `README.md` để biết cấu trúc repo và cách chạy. Engine dùng chung ở `engine/`; mỗi series nằm trong `series/<tên>/`.

## Ba series (người dùng chốt 2026-12-29, thêm Affiliate 2026-12-30)
1. **2D_3D** (`series/2D_3D/`): nhân vật 2D trên nền 3D Blender. Người dùng đã đồng ý hướng hình ảnh này. Luật quay: `series/2D_3D/docs/QUAY_PHIM.md`. Chưa đăng.
2. **3D_3D** (`series/3D_3D/`): video dài, khung ngang. Từ 2026-12-30 (người dùng chốt): nhân vật 2D đầu tròn trên nền 3D màu đậm, bóng bẩy (kiểu Ricks Clips), thay cho nhân vật 3D; tập 1 làm lại theo kiểu này.

3. **Affiliate** (`series/Affiliate/`): người dùng gửi link sản phẩm TikTok Shop, Claude làm video giới thiệu để họ tự đăng TikTok. Cách làm: `series/Affiliate/README.md`. Video ở `output/<mã sản phẩm>.mp4`; quy ước tập, giọng đọc và diễn xuất bên dưới không áp dụng.

**Chỉ ba series này** (người dùng: đừng tạo series dư thừa). Trong `series/` không để thư mục nào khác; ghi chép nghiên cứu ở `docs/nghien_cuu/`. Video ở `series/<mã>/output/epNN_FULL.mp4`.

Mục tiêu người dùng đặt: 100.000 đến hơn 1.000.000 view mỗi video.

Mọi series cũ và mã sản xuất của chúng đã xoá theo yêu cầu (2026-12-29). Không khôi phục, không đăng lại. Video đã đăng trên YouTube/Facebook/TikTok giữ nguyên. Workflow `publish` (`.github/workflows/publish.yml`) đang tắt; bật lại phải push mã mới trước và đặt `"publish": "tu_dong"` cho series được đăng.

**Quy ước một tập:** kịch bản ở `series/<mã>/epNN/lines.py` (`TITLE`, `LINES`); lệnh render khai ở `series.json`, in `TIEN_DO <phần trăm> <việc>`, chỉ tạo `output/epNN_FULL.mp4` khi đã hoàn chỉnh.

**Mã dùng chung (`core/`, `studio/`, `engine/`) không được ghi tên series nào** và không chứa nội dung của series (`tests/test_series_independent.py` chặn). Hệ thống làm cho mọi series.

## Ai duyệt (người dùng yêu cầu, 2026-12-29)
Mọi việc duyệt, review, kiểm tra là của **Claude**; người dùng chỉ theo dõi và nhắn khi có vấn đề. Đừng thêm "việc cần làm" cho người dùng (trừ việc phải có tay người: cắm điện, đăng nhập lại, đóng chương trình) và đừng dừng lại chờ họ duyệt mẫu: tự xem, tự chấm, làm, rồi báo lại. Vẫn hỏi trước khi xoá dữ liệu hoặc đổi luật/thiết kế họ đã đặt.

Trong hệ thống: **Sếp Claude** là người **quyết định cuối** và việc được làm ngay, không giới hạn số lần hỏi. Người dùng không theo dõi liên tục.

## Quy ước kỹ thuật
- Script vào qua `engine/paths.py`. Series mặc định lấy từ `series/kenh.json`.
- File tạm nặng ở `C:\Users\as\tdk_work\` (ổ D còn ít chỗ). Xóa khung sau khi ghép xong mp4.
- Windows + Git Bash; Python 3.13 có pycairo/numpy/opencv/Pillow. TTS chỉ trong venv ở `C:\Users\as\tdk01\.venv`.
- Chỉ gửi nội dung kịch bản (không có thông tin cá nhân) cho dịch vụ TTS. Không tự tắt trình duyệt/lấy cookie người dùng.
- Không xoá dữ liệu của người dùng khi chưa được hỏi.

## Chất lượng hình và tiếng
- Giọng: VieNeu local; luôn cắt khoảng lặng bằng `voicefx.tighten_dir` trước khi dựng. Không để khoảng lặng nhiều giây giữa các câu.
- Tên file ra không có đuôi phiên bản; bản mới ghi đè bản cũ.
- Phải tự xem khung thật (toàn khung + crop) và chấm >= 9/10 trước khi gọi là đạt.
- Cảnh đánh / cảnh hành động (người dùng yêu cầu ghi nhớ): di chuyển thật khắp sân khấu, vũ khí gắn tay, chiêu có tên, hiệu ứng va chạm, bối cảnh phản ứng, camera bám; không được là con rối đứng yên kèm chữ.
- Cảnh thoại: diễn xuất toàn thân, người nghe phản ứng, camera luôn chuyển động. Cảnh đông người chia tầng sâu, không che mặt.

## Thứ tự thiết kế video (người dùng chốt 2026-12-30, cả video ngắn và dài)
Bối cảnh → nhân vật → biểu cảm và chuyển động → hiệu ứng, chuyển cảnh, máy quay → soát tổng thể. Mỗi bước so với video Ricks Clips loại nhân vật 2D trên nền 3D, đạt rồi mới sang bước sau. Chi tiết và phần bổ sung: `docs/QUY_TRINH_THIET_KE.md`. Có cải tiến nào làm video tốt hơn thì tự ghi ngay vào tệp đó, không chờ nhắc.

## Tập đã đăng thì KHÔNG làm lại
Tập đã đăng hoặc đã hẹn lịch (`series/<tên>/publish/state.json`) thì không render, không sửa. Đã có video full cũng không render lại, chỉ sửa mã để tập sau không bị.

## Họp, nghiên cứu, đổi hướng (người dùng yêu cầu)
Cần là họp (`core/meetings.py`), họp thì phải làm và có bằng chứng (`core/followup.py`). Hệ thống phải tự động và ngày càng tốt hơn, không chờ người dùng gửi kênh hay ý tưởng; hướng không phát triển được thì được dừng và chuyển. Học khuôn của kênh khác, không chép nhân vật/cốt truyện/ảnh.
**Hiện chưa có:** tự viết kịch bản, tự dựng tập, tự nghiên cứu thị trường hằng ngày (bản cũ viết riêng cho series đã xoá). Cần viết lại theo kiểu chung cho mọi series.
