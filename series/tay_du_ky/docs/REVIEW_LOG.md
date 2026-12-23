# REVIEW LOG – Tây Du Ký 4.0 (người review khó tính, cổng 9/10)

## Vòng 1 – 2026-12-22 – Nhân vật v3 + Bối cảnh v2 (đã ghép thử nhân vật vào cảnh)
KẾT QUẢ: **KHÔNG ĐẠT** (nhiều mục < 9). Không được dùng để dựng tập chính thức.

### Nhân vật
| Hạng mục | Điểm | Lỗi chính |
|---|---|---|
| Nhận dạng & silhouette | 8.5 | 5 vai phân biệt được; Tiểu hòa thượng/Đường Tăng đầu trọc giống nhau khi nhìn nhanh |
| Giải phẫu & tư thế | 7 | Mới có đứng + vài dáng tay; thiếu đi/chạy/ngồi/quỳ/gõ phím/ngã; thân vẫn hơi cứng |
| Mặt & biểu cảm | 7 | Chưa có bộ khẩu hình nói (viseme) và chớp mắt => KHÔNG lip-sync được; kính Lê Minh tối khi cáu/láu |
| Trang phục & phụ kiện | 8.5 | Đúng spec; cốc cà phê lệch tay; mõ/bánh bao tiểu hòa thượng nhỏ; gậy Ngộ Không cầm cứng |
| Chất lượng render | 8.5 | Nét đậm nhạt ổn; kéo giãn ngang (scale thân) làm viền hơi méo ở Đường Tăng/Ngộ Không |
| Nhất quán | 8 | Cần kiểm tra lại sau khi thêm tư thế |
| Tích hợp vào cảnh | 6 | Chưa có rim light/tông màu cảnh -> nhìn như dán; chưa có bóng đổ hướng đúng |

### Bối cảnh
| Hạng mục | Điểm | Lỗi chính |
|---|---|---|
| Bố cục & vùng diễn | 8.5 | Nhân vật chỉ cao ~43% khung (cần >=55% cho cảnh thoại); lab: nhân vật che màn hình chính |
| Chiều sâu | 8.5 | Tiền cảnh lá ở cảnh đường núi nhòe thành mảng xanh lớn, hơi thô |
| Ánh sáng & màu | 8.5 | Ban ngày hơi bệt ở nền đá chùa; Ngũ Hành Sơn mặt núi nhiều mảng sáng tối chồng nhau |
| Chi tiết & chất liệu | 8 | Nền đá sân chùa còn nhạt; sư tử đá quá "hài", chưa hợp tông chùa cổ |
| Tương phản với nhân vật | **6** | Ngộ Không (vàng) chìm trên nền hoàng hôn cam; Đường Tăng (cam-vàng) chìm trên cổng đỏ và núi nâu |
| Kỹ thuật | 8 | Chữ Hán trên bùa chưa xác minh hiển thị đủ 5 chữ đúng; dải đỏ trên bìa poster lab chưa soi |
| Chi tiết kể chuyện | 8.5 | Có đủ; khe đá cho Ngộ Không chưa vẽ rõ |
| Sẵn sàng chuyển động | 6 | Mới là 1 ảnh phẳng; chưa tách lớp (trời/xa/gần/tiền cảnh) cho parallax |

### Hàng đợi sửa (ưu tiên)
1. [Nghiêm trọng] Tích hợp: rim light + tông màu cảnh + bóng đổ cho nhân vật; xử lý nền sau lưng để nhân vật nổi (NHS, sân chùa).
2. [Nghiêm trọng] Bộ viseme + chớp mắt cho 5 vai (chuẩn bị lip-sync).
3. Bộ tư thế: đi/chạy, ngồi, quỳ, gõ phím, ngã, chỉ tay, khoanh tay, ôm đầu.
4. Cỡ nhân vật trong khung cảnh thoại (R≈150) và bố cục lab không che màn hình.
5. Tách lớp bối cảnh (xuất PNG từng lớp) cho parallax.
6. Làm gọn mặt núi Ngũ Hành Sơn; làm đậm nền đá sân chùa; sư tử đá nghiêm hơn; tiền cảnh lá đường núi bớt mảng.
7. Kiểm tra chữ Hán + chính tả mọi biển/bảng.
8. Sau đó review lại toàn bộ, ghi Vòng 2.

## Vòng 2 (integ3: stage.py + layers + visemes + poses, zoom 1.45, ảnh build/integ3.png)
Nhân vật: nhận diện 8.5 | giải phẫu/pose 8 (đã có 17 pose, chưa thử hết ở R lớn) | mặt/biểu cảm 8.5 (đã có viseme, chưa có anim) | trang phục 8.5 | render 8.5 | nhất quán 8.5 | hòa cảnh 8 (rim/tint/halo/bóng đã có; nổi khỏi nền tốt hơn rõ; kích thước ~60% khung OK)
Bối cảnh: bố cục 8.5 | chiều sâu 8.5 (đã tách lớp) | ánh sáng 8.5 | chi tiết 7.5 (đá NHS rối, sân đá nhạt) | tương phản với nhân vật 8.5 | kỹ thuật 8.5 | kể chuyện 8 (sư tử đá còn hoạt hình) | sẵn sàng chuyển động 7.5 (pan/parallax chưa dùng, lá tiền cảnh còn lem)
KẾT LUẬN: CHƯA ĐẠT (còn mục <9). Việc tiếp: mặt đá NHS, sàn đá sân chùa, sư tử đá, lá tiền cảnh đường núi, kiểm chữ Hán/Việt, pan/parallax, anim.py (viseme+blink).

## Vòng 3 (sửa nền: NHS vỉa đá, sàn sân, sư tử, lá đường núi)
- Lá tiền cảnh đường núi: gọn hơn, chỉ ở hai mép, nét hơn -> 8.5
- Sư tử đá: mày dữ, mắt nhỏ, răng nanh -> vẫn hơi dễ thương, 7.5
- Sàn sân chùa: đa dạng gạch hơn -> 8
- Mặt đá Ngũ Hành Sơn: có vỉa ngang + mặt phẳng sáng/tối nhưng vẫn giống tường sọc + tam giác, thiếu khối núi đá thật -> 7 (KHÔNG ĐẠT, cần vẽ lại bằng khối đá đa giác lớn + shading)
- Nhân vật trong cảnh NHS: nổi rõ, OK 8.5.
KẾT LUẬN: CHƯA ĐẠT. Còn: vẽ lại hẳn mặt đá NHS, sư tử đá, kiểm chữ, parallax, anim.py.

## Vòng 3b – Núi đá Ngũ Hành Sơn vẽ lại bằng khối đá đa diện (sườn sáng/tối, vết nứt, bóng, viền sáng)
Mặt đá NHS: đọc được là khối núi đá, tương phản sáng-tối theo hướng mặt trời -> ~8.3 (còn thiếu texture đá mịn + khe hở Ngộ Không). Chữ Hán 唵嘛呢叭咪 đúng. Chưa đạt 9.

## Vòng 4
- NHS: thêm texture hạt đá + khe hở nhốt Ngộ Không (có mắt vàng lóe) -> 8.7
- Sư tử đá vẽ lại (hàm vuông, mày dữ, nanh, bờm khối đá) -> 8.3
- Chữ: biển "TÂY THIÊN →/← CHÙA" mũi tên bị lỗi ô vuông (font thiếu glyph) -> ĐÃ SỬA bằng vẽ tay; SƠN MÔN, BẢO ĐIỆN, WESTWARD, 唵嘛呢叭咪 đúng.
- Parallax pan (stage.shot pan=) chạy được: far/mid trượt chậm hơn ground; fg nhanh hơn. build/pan.png
- anim.py: viseme theo nguyên âm tiếng Việt + chớp mắt ngẫu nhiên.
KẾT LUẬN: nền ~8.5, chưa đạt 9 ở sư tử đá và sàn sân; cần review lại toàn bộ ở khung thật.

## Vòng 5 – review kỹ ở khung 1920x1080 thật (j1 lab, j5 courtyard, j3 NHS, j4 road)
LỖI NẶNG tìm thấy & ĐÃ SỬA:
1. Lab: mặt Lê Minh cháy trắng (bloom của hậu kỳ + tint) -> thêm roll-off highlight (tanh) trong light_char, tint lạnh đậm hơn, cap .86 cho lab. Hết cháy.
2. Mắt nhân vật có "quầng đen gấu trúc" khi phóng to (viền mắt R*.05, mi trên 2.6x) -> viền R*.036, mi 2.2x. Mắt sạch, vẫn rõ nét.
Điểm hiện tại: nhân vật nhận diện 8.8 | pose 8.5 | mặt 8.8 | trang phục 8.8 | render 8.8 | nhất quán 8.8 | hòa cảnh 8.8
Nền: bố cục 8.7 | sâu 8.7 | ánh sáng 8.7 | chi tiết 8.3 | tương phản 8.8 | kỹ thuật 8.7 | kể chuyện 8.5 | sẵn sàng chuyển động 8.5 (pan OK, chưa có anim mây/khói)
CHƯA ĐẠT 9. Còn: núm cửa trùng đinh (courtyard), sàn đá nhạt, sư tử đá, pose lab chưa tự nhiên, hạt mịn ở NHS.

## Vòng 6
- Núm cửa không còn đè đinh (courtyard) -> sửa xong.
- Sàn sân: thêm rêu, vết nứt, mảng sáng/tối -> 8.5 (vẫn là gạch phẳng kiểu vector, khó lên 9 nếu không đổi phong cách chi tiết).
- Pose lab (tay ôm đầu hoảng hốt) chấp nhận được cho cảnh sốc -> giữ.
Điểm ước lượng: nhân vật 8.8 trung bình, nền 8.6. CHƯA ĐẠT 9 theo chuẩn tự đặt. Đề xuất: làm clip thử cảnh 1 để người dùng chấm (điểm người dùng quyết định).

## Clip thử cảnh 1 (build/TDK_S1E01_scene1_test.mp4, 41s, 24fps, 1920x1080) – tự chấm khi chưa có ý kiến người dùng
Làm được: giọng VieNeu (mặc định), khẩu hình theo nguyên âm + chớp mắt, phụ đề từng cụm có tô từ đang đọc, camera push-in/shake, báo động đỏ, HOST SELECTED, bay lên + trắng xóa + boom, SFX + nhạc nền.
Lỗi tự thấy (hoạt hình ~6.5/10, KHÔNG ĐẠT): pose gõ phím tay ở bụng chứ không chạm bàn phím; Minh nhỏ/đứng giữa phòng không có ghế; hộp báo động che mặt Minh; kính tím lạ; cảnh quá tĩnh (chỉ 1 nhân vật, 1 phòng, chưa có cắt cảnh cận monitor); không có đồ bay (ghế, cốc, dép); giọng đọc 1 giọng mặc định, lời thoại phẳng, chưa có cảm xúc; thời gian đọc không khớp đúng từng từ (ước lượng tỉ lệ).

## Clip thử v2 (TDK_S1E01_scene1_test_v2.mp4) – đã sửa lỗi hình
Sửa: Minh đứng sau bàn, bàn phím/mặt bàn che tay => đúng tư thế gõ phím; hộp báo động chuyển xuống dưới, không che mặt; bỏ mắt 'smug' (hết kính tím); thêm cận cảnh màn hình (12–14s, 20–22s); thêm đồ bay (ghế, cốc, dép, giấy) khi bị hút.
Còn: giọng đọc mặc định, thời điểm từng từ ước lượng, cảnh vẫn 1 nhân vật.

## Vòng 2026-12-22 (đêm) – biểu cảm mới, giọng VieNeu rút gọn, cảnh 4–8
- Hệ biểu cảm mới (engine/acting.py, dialogue.py, play.py): miệng/mắt đổi theo từng câu, FX (?, !, gân, hơi, mồ hôi, tia sáng), squash&stretch khi nói, camera punch. Đã cắt khoảng lặng thoại (voicefx.tighten) – khoảng lặng giữa các câu ≤ 0.12–0.45 s.
- Giọng: quay lại VieNeu 100% (Gemini chỉ giữ làm dự phòng). Cảnh 1 rút từ 45.8 s còn ~27 s.
- Cảnh 4–8 dựng bằng engine/play.py. Đã xem khung mẫu cảnh 4, 5, 6, 7, 8.
- CHƯA CHẤM ĐIỂM 9/10 – chưa nghe giọng VieNeu trong clip, chưa xem toàn bộ clip. Điểm của người dùng là quyết định cuối.
- Lỗi/điểm yếu đã biết: tảng đá che Ngộ Không còn phẳng/đơn giản; pose 'sit' chưa thấy rõ trong khung cảnh 4–6; chữ trong bảng HUD nhỏ; cảnh 1 đoạn zoom m4 từng cắt đỉnh đầu (đã sửa cho v5); sư tử đá ~8.3, sàn sân ~8.5, núi NHS ~8.7 (chưa ≥9).
