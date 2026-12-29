# 2D_3D – luật quay dựng

Series giải thích "vì sao" bằng một câu chuyện ngắn, khung dọc 1080x1920, một giọng kể (VieNeu "Thiện Minh", tempo 1.12).
Học nghề quay của @RicksClips3000 (xem `docs/nghien_cuu/RicksClips3000.md`); nhân vật, câu chuyện, giọng là của riêng ta.

## Mức đạt (chủ kênh chốt 2026-12-30, hạ từ 9 xuống 8 rồi 7,5 cùng ngày; chấm bằng hai người trở lên, lấy trung bình)
Video series này **luôn lấy @RicksClips3000 làm gốc đối chiếu** và phải được **từ 7,5/10** trở lên mới gọi là đạt.
Chấm bằng cách đặt khung thật của mình cạnh khung video mẫu, cho điểm từng mục: thiết kế nhân vật, diễn xuất, bối cảnh và đạo cụ,
máy quay, ánh sáng và màu, kể chuyện bằng hình, phụ đề. Máy đọc mức này ở `series.json`, khối `review`.

## Cách dựng
- **Nền 3D** (Blender EEVEE, `scene3d.py`) + **nhân vật 2D** vẽ bằng cairo (`chars.py`) ghép lên theo cùng một phép chiếu (`plan.py`).
- Một thế giới duy nhất; mọi địa điểm nằm trong đó để máy bay thẳng từ chỗ này sang chỗ kia.

## Luật máy quay (đo từ video mẫu)
1. Khung đầu tiên đã đang chuyển động: đẩy vào nhân vật chính.
2. Máy không bao giờ đứng yên, kể cả cảnh "tĩnh" vẫn trôi và rung cầm tay.
3. Đổi đoạn bằng **bay một mạch** (0,5s, nâng theo quãng đường, mở góc, nhoè theo hướng), không cắt cứng.
4. Mỗi đoạn một kiểu máy khác đoạn trước: đẩy vào, nâng cao lộ không gian, bám ngang, lượn vòng, góc thấp, lùi ra, nhìn dọc từ trên cao, soi cận chi tiết.
5. Mỗi đoạn 2–4 giây.
6. Chi tiết mấu chốt của lời giải thích phải được máy soi cận đúng lúc nhắc tới.
7. Phụ đề 1–2 từ, trắng viền đen, giữa dưới khung.
8. Người phải to trong khung; mỗi người một khuôn đầu, đang làm một việc và nhìn theo việc đó. Đặt người phía trên dải phụ đề (y≈1475).
9. Nguyên lý phải thấy được bằng mắt: thước đo biên độ, mốc độ cao, mũi tên chỉ đúng vết nứt.

## Kiểm trước khi dựng cả tập
`python build.py xem <giây> ...` rồi xem tờ khung: không cột/lan can chắn mặt, không khung trống chỉ có trời, mỗi người đúng chỗ.
Khung thử được dựng lại từ đầu mỗi lần; riêng khung dựng thật (`bg/`) phải xoá tay sau khi sửa cảnh.
