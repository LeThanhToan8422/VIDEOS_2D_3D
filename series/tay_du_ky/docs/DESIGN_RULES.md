# TÂY DU KÝ 4.0 – QUY TẮC THIẾT KẾ & CỔNG DUYỆT 9/10

Áp dụng cho series "Tây Du Ký 4.0" (hài, 2D chibi, khổ ngang 1920x1080, thoại tiếng Việt).
KHÔNG áp dụng cho kênh Shorts "Tiny Whys" (xem CLAUDE.md / STYLE_GUIDE.md).
Thư mục làm việc: `C:\Users\as\tdk01\` (ổ D: đầy). Code: `chibi.py`, `chibi2.py` (nhân vật), `bg.py`, `scenes2.py` (bối cảnh v2).

## 0. VAI TRÒ BẮT BUỘC: THIẾT KẾ + NGƯỜI REVIEW KHÓ TÍNH (OCD)
Claude làm hai vai tách bạch: (1) người thiết kế, (2) người review độc lập, khó tính, soi từng pixel.
- **Cổng đạt: MỌI hạng mục >= 9/10. Một hạng mục dưới 9 = KHÔNG ĐẠT, phải sửa rồi review lại.** Không làm tròn lên, không "tạm được".
- Lỗi mức NGHIÊM TRỌNG (nhân vật chìm vào nền, sai chữ/chính tả, cháy sáng, cắt xén, lỗi vẽ rõ, sai nhận dạng nhân vật) = tự động trượt dù điểm khác cao.
- Phải THẤY ảnh thật (Read ảnh) trước khi chấm. Cấm chấm theo trí nhớ hay theo "chắc là ổn".
- Review trên 3 mức: (a) toàn khung, (b) crop phóng to 100% từng góc/nhân vật/đồ vật chính, (c) **ghép nhân vật vào bối cảnh ở đúng kích thước video** (integration test).
- Mỗi vòng ghi vào `REVIEW_LOG.md`: điểm từng hạng mục, danh sách lỗi (kèm vị trí), việc sửa. Báo cho người dùng điểm thật, kể cả khi thấp.
- Sau khi sửa phải review lại TOÀN BỘ hạng mục bị ảnh hưởng (sửa A có thể làm hỏng B).

### Thang điểm
10 = không tìm ra lỗi dù soi kỹ, sẵn sàng phát hành. 9 = chỉ còn lỗi cực nhỏ, không ai nhận ra khi xem video. 8 = đẹp nhưng người tinh ý thấy lỗi. <=7 = có lỗi rõ.

## 1. QUY TẮC NHÂN VẬT
### 1.1 Tạo hình chung
- Chibi đầu to: đầu ~ bán kính R, thân+chân ~ 3R. Viền mực `#170F0F`; đầu dày ~0.07R, **nét dày hơn ở nửa dưới-phải** (nét đậm nhạt, không đều tăm tắp).
- Tô cel + chuyển sắc nhẹ + bóng cong dưới-phải + điểm sáng (specular) trên đầu + viền sáng (rim) bên phải. Thân áo: gradient, vệt sáng bên trái, 2–3 nếp vải.
- Bóng đổ dưới cằm xuống ngực (đầu không "nổi" trên thân). Bóng đất mềm dưới chân.
- Mắt: lòng trắng + TRÒNG màu + đồng tử + 2 điểm sáng (1 lớn, 1 nhỏ) + mí trên dày. Có mũi. CẤM mi cong dài (làm nhân vật nam thành nữ tính). Cỡ mắt vừa phải (mắt quá to = rùng rợn).
- Tay: có khuỷu cong, bàn tay có ngón cái + ngón. Không tay ống thẳng.
- Mỗi nhân vật 1 SILHOUETTE khác nhau (nhận ra khi tô đen): Lê Minh cao gầy; Đường Tăng tròn bụng; Ngộ Không gầy dẻo chân dài + 2 lông trĩ; Tiểu hòa thượng nhỏ tròn; System là khối robot nổi.
- CẤM dùng nhân vật/logo kênh khác.
### 1.2 Phụ kiện nhận dạng BẮT BUỘC (thiếu = lỗi)
- Lê Minh: kính gọng mảnh, tóc dựng gai + 1 sợi ahoge, thâm quầng mắt, râu lún phún, headphone quàng cổ, thẻ nhân viên dây đỏ, áo terminal `>_`, dép tổ ong đỏ, cốc cà phê (khi cần).
- Đường Tăng (thân xác, hồn Lê Minh): đầu trọc bóng + 3 chấm sẹo, ria cong + chòm râu, cà sa ghép ô viền đỏ-vàng + khoen vai, tràng hạt, tích trượng đầu vàng, tay nải kinh, bó chân + dép rơm. Biểu cảm là của Lê Minh (láu, hoảng, bất lực) nhưng khuôn mặt/ria/đầu trọc là của Đường Tăng.
- Tiểu hòa thượng: áo xám cổ chéo, mõ gỗ ở hông, tay nải xanh, tràng hạt nhỏ, dép rơm, bánh bao khi có cảnh bánh bao; má hồng.
- Tôn Ngộ Không: mũ phượng sí 2 lông trĩ + vành kim cô, giáp vàng vảy, vai gai, váy da hổ, áo choàng đỏ, đuôi, giày mây, gậy Như Ý (đỏ bịt vàng), mặt trái tim sáng, râu má, mắt vàng cam.
- WESTWARD SYSTEM: robot màn hình xanh lơ, ăng-ten đỏ, vòng kim cô vàng trên đầu, găng tay bay, chuỗi hạt, bảng tên `WESTWARD`, vòng hologram. Giọng "mặt đơ": mắt dẹt/cười nhẹ, không bao giờ cười tươi.
### 1.3 Bộ biểu cảm & tư thế (tối thiểu để dùng)
- Lê Minh/Đường Tăng: sốc, hoảng, cáu, láu cá, bất lực (mặt đơ), tự tin, cười đểu, khóc/ấm ức, ngạc nhiên vui. Ngộ Không: giận, khinh, nghi ngờ, bất ngờ, cười ha hả. Tiểu hòa thượng: vui, sợ, ngơ.
- **Bộ khẩu hình nói (viseme) tối thiểu 5 dạng + chớp mắt** cho mọi nhân vật có thoại (đóng, a, o, e, u/m). Chưa có = chưa dùng được cho video.
- Tư thế cần có: đứng, đi/chạy, ngồi, quỳ, gõ phím, chỉ tay, khoanh tay, ôm đầu, ngã/bẹp. Luôn nghiêng thân/đầu nhẹ, KHÔNG đứng thẳng đối xứng cứng đơ.
- Chuyển động khi dựng: chớp mắt, thở/nhún, đuôi Ngộ Không vẫy, squash & stretch ở câu bựa.
### 1.4 Tích hợp vào cảnh (hay bị quên)
- Nhân vật PHẢI chịu ánh sáng của cảnh: phủ tông màu cảnh nhẹ, **viền sáng (rim light) theo hướng nguồn sáng chính**, bóng đổ cùng hướng với bóng của vật khác.
- Nhân vật phải NỔI: kiểm tra tương phản giá trị (sáng/tối) và màu với nền ngay sau lưng. Nếu chìm (vàng trên cam, cam trên đỏ) => dùng viền sáng/halo, làm tối-nhạt nền phía sau, hoặc đổi vị trí. Không đổi màu nhân vật.
- Cỡ nhân vật: cảnh trung = cao >= 55% khung hình (R ≈ 150); cận cảnh thoại = đầu lớn; cảnh toàn mới được nhỏ (~43%).
## 2. QUY TẮC BỐI CẢNH
- 1920x1080, đường chân nhân vật y≈880. Dải x 550–1500 × y 450–900 là **vùng diễn: không đặt chi tiết sặc sỡ/chữ/ánh sáng gắt** để nhân vật không bị chọi.
- Tầng lớp bắt buộc: trời/hậu cảnh xa (làm NHÒE + sương) → trung cảnh → mặt đất → đồ vật có **bóng tiếp xúc** → **tiền cảnh mờ làm khung** (lá, cành, cỏ) → hạt bụi/bokeh/tia sáng.
- Ánh sáng điện ảnh: luôn có tương phản ấm/lạnh (lab: đèn bàn cam vs màn hình/neon xanh; ngoài trời: nắng ấm vs bóng tím-xanh). Có nguồn sáng chính rõ ràng, hào quang (bloom) vừa phải.
- Chất liệu: vân gỗ, gạch/đá từng viên khác màu, rêu, ngói. Mặt phẳng tô một màu trơn = lỗi.
- Viền bối cảnh MỀM hơn viền nhân vật (màu đậm của chính vật, không đen tuyền) để nhân vật nổi.
- Mỗi cảnh có 1 "chữ ký" kể chuyện: lab = poster Tây Du Ký + màn hình WESTWARD; chùa = gương đồng; Ngũ Hành Sơn = bùa phong ấn + khe đá Ngộ Không; đường = biển TÂY THIÊN.
- Kỹ thuật ảnh: không cháy trắng (<2% pixel >97% sáng ở vùng không phải nguồn sáng), không đen bệt, không banding, grain nhẹ, vignette nhẹ. Hậu kỳ `finish2()`: ban ngày exposure 0.9/bloom 0.2/ngưỡng 0.82/sat 1.3; ban đêm bloom ~0.38/ngưỡng 0.66.
- Chữ trong cảnh: đúng chính tả tiếng Việt, đủ dấu; chữ Hán phải kiểm tra hiển thị đúng. Không để chữ bị che/tràn khung.
- Hậu cảnh phải "sống" khi dựng: tách lớp (trời/xa/gần/tiền cảnh) để camera parallax, mây trôi, sao nhấp nháy, khói hương, lá rơi.
## 3. RUBRIC CHẤM ĐIỂM (mỗi mục phải >= 9)
Nhân vật: (1) Nhận dạng & silhouette; (2) Giải phẫu & tư thế; (3) Mặt & biểu cảm (kèm viseme); (4) Trang phục & phụ kiện đúng spec; (5) Chất lượng render (nét, bóng, màu); (6) Nhất quán qua các biểu cảm/tư thế; (7) Tích hợp vào cảnh (ánh sáng, nổi bật, tỉ lệ).
Bối cảnh: (1) Bố cục & vùng diễn; (2) Chiều sâu; (3) Ánh sáng & màu; (4) Chi tiết & chất liệu; (5) Tương phản với nhân vật; (6) Kỹ thuật (cháy sáng, chữ, artefact); (7) Chi tiết kể chuyện; (8) Sẵn sàng chuyển động (tách lớp).
Cảnh dựng/clip (về sau): nhịp cắt & hài; lip-sync & phụ đề; âm thanh (giọng, SFX, nhạc, âm lượng); chuyển động mượt; không lỗi hình. Cùng cổng 9/10.
## 4. QUY TRÌNH
Thiết kế → render → review 3 mức (§0) → ghi REVIEW_LOG → sửa → review lại → chỉ khi đạt 9/10 mọi mục mới dùng và mới báo "đạt" cho người dùng. Người dùng có thể cho điểm khác; điểm của người dùng là cuối cùng.
