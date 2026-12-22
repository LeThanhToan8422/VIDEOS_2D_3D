# STYLE GUIDE – Video "2D character trên nền 3D" (hybrid)

Nguồn tham chiếu: "Why They Put Tires on a Train" (kênh Timeless moments), phân tích từ file video 1080x1920, 30fps, 73 giây.
Khung hình tham chiếu: thư mục `reference/`.

> Lưu ý bản quyền: sao chép PHONG CÁCH (kỹ thuật, màu, nhịp, bố cục) thì được.
> Nhưng hãy tự thiết kế nhân vật, logo và tên kênh riêng. Đừng dùng lại nhân vật hoặc logo chữ "T" của kênh gốc.

---

## 1. Tổng quan công thức

| Yếu tố | Mô tả |
|---|---|
| Thể loại | Shorts giải thích kiến thức ("Why they put ... ") kể chuyện bằng hoạt hình ngắn |
| Khung hình | Dọc 9:16, 1080x1920, 30 fps |
| Độ dài | 60–75 giây |
| Nhân vật | 2D vẽ tay, kiểu stickman đầu to, viền đen dày, tô phẳng |
| Bối cảnh | 3D render chất lượng cao (ánh sáng điện ảnh, vật liệu thật) |
| Kết hợp | Nhân vật 2D đặt vào cảnh 3D, có bóng đổ và camera 3D chuyển động |
| Phụ đề | Từng từ một, chữ trắng viền đen dày, giữa-dưới khung hình |
| Âm thanh | Giọng đọc (voice-over) + nhạc nền, AAC 44.1kHz stereo, mean khoảng -18 dB, peak -1.5 dB |

---

## 2. Nhân vật (2D)

**Hình dáng (character design)**
- **Đầu:** rất to, tròn hoặc hơi bầu, màu trắng ngà. Chiếm khoảng 40–45% chiều cao cơ thể.
- **Thân:** hình khối đơn giản (thân bầu như viên thuốc/quả trứng), mặc áo có chi tiết nhỏ (túi, nút, khăn quàng, cà vạt).
- **Tay chân:** que đen mảnh, đầu tay chân tròn nhỏ (như khớp), không có bàn tay hay bàn chân chi tiết. Chân dài, thẳng.
- **Viền:** đen, dày đều (khoảng 4–6 px ở 1080 rộng), bo tròn đầu nét.
- **Tô màu:** màu phẳng, thêm 1 lớp bóng nhẹ (cel shading 1–2 tông) và vệt sáng nhỏ. Không gradient mượt.
- **Mặt:** mắt tròn có đồng tử, mi mắt dạng nét, lông mày đậm; mũi ít hoặc không có; ria mép/miệng nhỏ. Biểu cảm phóng đại (sốc, mệt, đắc ý, hoảng).
- **Đặc điểm nhận dạng mỗi vai:** mỗi nhân vật có 1 phụ kiện nổi bật (mũ lưỡi trai, mũ đội trưởng ga xanh viền vàng, búi tóc, kính, tóc xoăn đỏ) để người xem nhận ra ngay từ xa.

**Bảng màu nhân vật (tham khảo, lấy từ khung hình)**
- Da/đầu: trắng ngà `#F2EBDD`
- Viền: đen `#15110F`
- Áo vàng cam: `#E8A53A` (bóng `#B9741C`)
- Áo xanh lá đậm (đội trưởng): `#1F4A3A`, mũ xanh `#2E7D4F`, viền vàng `#E5B93C`
- Áo xanh navy: `#1E2A4A`
- Khăn/ghi chú đỏ: `#C8232C`
- Tóc nâu cam: `#B8651E`

**Hoạt hình nhân vật**
- Kỹ thuật cut-out rig: tách đầu, thân, từng tay chân, mắt, miệng thành các layer.
- Chuyển động: nhún nhẹ khi nói, đầu nghiêng, tay vung theo lời. Có thể giữ pose 2–3 khung rồi đổi (kiểu "on twos"), không cần mượt tuyệt đối.
- Đổi mặt bằng cách hoán sprite (mắt, miệng) theo cảm xúc, không xoay 3D.
- Khi nhân vật chạy, đi: chân que bước, có bụi khói 2D vẽ tay phía sau.
- Nhân vật hay đứng yên ở giữa-dưới khung hình khi nói, chiếm khoảng 40–60% chiều cao khung hình ở cảnh cận.

---

## 3. Bối cảnh (3D)

**Chất lượng render**
- Phong cách stylized realistic: mô hình đơn giản nhưng vật liệu, ánh sáng và độ sâu như phim hoạt hình 3D (Pixar/Disney nhẹ).
- Có ánh sáng điện ảnh: nắng chiếu nghiêng, rim light, bloom ở đèn, bóng mềm.
- Vật liệu: kim loại sơn đỏ bóng, đồng/vàng thau, gỗ, đá dăm, cát nứt, cỏ. Có texture chi tiết (đinh tán, bulông, vân gỗ).
- Camera: dùng độ sâu trường ảnh (DOF) nhẹ, làm mờ nền phía xa.

**Địa điểm đã thấy trong video (chủ đề tàu hỏa)**
1. Ngoài trời ban ngày: đầu tàu đỏ-kem viền vàng, đường ray, tà vẹt, cát khô vàng, trời xanh.
2. Sân ga ban đêm: mái che, đồng hồ, ghế dài cam, đèn vàng ấm, trời xanh đậm.
3. Trong toa tàu: sàn gỗ, ghế xanh đậm, đèn tròn vàng trên trần, phối cảnh một điểm tụ.
4. Đường ray đêm: hai đoàn tàu song song, cỏ xanh ở giữa, trời tím-xanh, đèn pha sáng.
5. Cận cảnh bánh xe: lốp đen, mâm bạc đỏ, bulông, khung gầm.

**Nguyên tắc dựng bối cảnh**
- Chọn 1–2 palette chính cho mỗi video, tương phản ấm/lạnh (đỏ-vàng-cam so với xanh navy).
- Ngày: ấm (cam, vàng, đỏ). Đêm: xanh navy + điểm sáng vàng ấm.
- Luôn có "điểm nhấn màu" lớn (tàu đỏ) làm nền để nhân vật trắng/vàng nổi bật lên.
- Dựng góc thấp (low angle) và góc rộng để vật thể to, tạo cảm giác hoành tráng.

---

## 4. Bảng màu tổng thể

| Vai trò | Màu | Hex tham khảo |
|---|---|---|
| Đỏ chủ đạo (vật thể chính) | đỏ đô | `#701A1F` → `#C8232C` |
| Vàng/đồng (viền, chi tiết) | vàng ấm | `#E5B93C`, `#BE9250` |
| Cát/đất ngày | be vàng | `#D1966A`, `#B58F6E` |
| Gỗ nâu | nâu ấm | `#66301B`, `#753A22` |
| Đêm nền | xanh navy | `#091F2B`, `#142236`, `#2E3148` |
| Bóng/tím đêm | tím than | `#48273D`, `#423441` |
| Điểm sáng đèn | vàng kem | `#E9D49E` |

Cân bằng: ~70% màu ấm bão hòa, ~30% màu tối lạnh. Độ tương phản cao, độ bão hòa cao, có vignette nhẹ.

---

## 5. Camera và nhịp dựng

- **Cắt cảnh:** cảnh ngắn, khoảng 3–6 giây, vì phụ đề đổi mỗi 0.3–0.5 giây.
- **Camera luôn chuyển động chậm:** đẩy vào (push-in), trượt dọc theo thân tàu, xoay quanh bánh xe, bay sát mặt đất dọc đường ray. Hiếm khi đứng yên cố định.
- **Góc máy:** thấp, rộng, nghiêng; cận cảnh vật thể (bánh xe, bulông) xen kẽ cảnh nhân vật.
- **Cấu trúc kể chuyện (khoảng 70s):**
  1. **Hook (0–5s):** câu hỏi/vấn đề gây tò mò + cận cảnh vật thể và nhân vật chính.
  2. **Vấn đề (5–20s):** giới thiệu nhân vật phụ, đặt ra tình huống.
  3. **Giải thích (20–55s):** các cảnh minh họa kiến thức, mỗi ý 1–2 cảnh, có hiệu ứng khói bụi, so sánh.
  4. **Kết (55–73s):** chốt ý, cảnh rộng, kết thúc nhẹ nhàng hoặc dí dỏm.
- **Chuyển cảnh:** cắt thẳng (hard cut) là chính, thỉnh thoảng chuyển bằng chuyển động camera.

---

## 6. Hiệu ứng (VFX)

- Bụi khói 2D vẽ tay (màu be nâu, hình mây tròn) khi bánh xe quay, nhân vật chạy.
- Bloom/glow ở đèn pha và đèn trần.
- Ánh sáng cạnh (rim light) vàng ở mép vật thể.
- Bóng đổ của nhân vật 2D xuống sàn 3D (bóng nâu mềm).
- Grain/nhiễu nhẹ + sharpen nhẹ khi xuất.

---

## 7. Phụ đề và đồ họa

- **Hiển thị 1 từ mỗi lần**, đổi theo nhịp giọng đọc.
- **Font:** sans-serif đậm (kiểu DejaVu Sans Bold / Montserrat ExtraBold).
- **Style:** chữ trắng `#FFFFFF`, viền đen dày (stroke khoảng 8–10 px), có đổ bóng nhẹ.
- **Vị trí:** giữa ngang, nằm khoảng 60–65% chiều cao khung hình (dưới nhân vật, trên vùng an toàn UI Shorts).
- **Cỡ chữ:** khoảng 60–70 px ở 1080 rộng.
- **Logo kênh:** nhỏ, góc trên bên phải, trong vòng tròn nhỏ. Dùng logo riêng của bạn.
- Vùng an toàn: chừa trên 200 px và dưới 350 px không đặt chữ quan trọng (UI của YouTube Shorts).

---

## 8. Âm thanh

- **Giọng đọc:** nam hoặc nữ, tiếng Anh rõ, tốc độ khá nhanh (~150–170 từ/phút), giọng kể chuyện thân thiện.
- **Nhạc nền:** nhẹ, nhỏ hơn giọng đọc 15–20 dB.
- **SFX:** tiếng bánh xe, còi tàu, khói xì, "whoosh" khi chuyển cảnh.
- **Loudness:** mục tiêu khoảng -14 LUFS, peak không quá -1 dB.

---

## 9. Quy trình sản xuất đề xuất

| Bước | Công việc | Công cụ gợi ý |
|---|---|---|
| 1 | Chọn chủ đề "Why they ..." + viết kịch bản 150–180 từ | ChatGPT/Claude, nguồn tra cứu |
| 2 | Tạo giọng đọc | ElevenLabs hoặc thu âm |
| 3 | Storyboard: chia 12–18 cảnh, ghi góc máy + câu thoại từng cảnh | Notion/Excel |
| 4 | Dựng bối cảnh 3D, animation camera, render PNG sequence | Blender (EEVEE/Cycles), asset từ Sketchfab/Kenney/Poly Haven |
| 5 | Thiết kế nhân vật 2D, vẽ các layer | Procreate / Photoshop / Krita / Illustrator |
| 6 | Rig + animate nhân vật cut-out | After Effects + Duik, hoặc Moho, Spine |
| 7 | Composite: ghép nhân vật lên nền 3D, thêm bóng, khói, glow | After Effects / DaVinci Resolve Fusion |
| 8 | Phụ đề từng từ (word-by-word) | CapCut/Premiere/DaVinci hoặc script Whisper + AE |
| 9 | Mix âm thanh, xuất 1080x1920 30fps H.264 | DaVinci/Premiere |

**Cách ghép nhân vật vào 3D (2 hướng)**
1. **Ghép hậu kỳ (dễ hơn):** render nền 3D từ Blender → bỏ vào After Effects → đặt nhân vật 2D lên, thêm bóng bằng layer bóng vẽ tay + blur, camera nền đã chuyển động nên cần nhân vật "bám" theo bằng track (hoặc để nhân vật đứng yên trong khung khi camera chuyển động chậm).
2. **Ghép trong 3D (chuẩn hơn):** nhân vật 2D là các image plane trong Blender (hoặc Grease Pencil), đặt trong cảnh 3D để camera chuyển động tự nhiên, có bóng thật. Tốn công hơn nhưng giống video gốc hơn.

---

## 10. Checklist "đúng phong cách"

- [ ] Khung 9:16, 1080x1920, 30fps
- [ ] Nhân vật đầu to, viền đen dày, tô phẳng, tay chân que
- [ ] Bối cảnh 3D có ánh sáng điện ảnh, vật liệu thật
- [ ] Tương phản ấm/lạnh, có 1 vật thể đỏ/vàng lớn làm điểm nhấn
- [ ] Camera luôn chuyển động chậm, góc thấp/rộng
- [ ] Bóng đổ nhân vật xuống nền 3D
- [ ] Khói bụi 2D vẽ tay khi có chuyển động
- [ ] Phụ đề từng từ, trắng viền đen dày, giữa-dưới
- [ ] Logo riêng ở góc trên phải
- [ ] Giọng đọc nhanh, rõ, nhạc nền nhỏ
- [ ] Cấu trúc: hook → vấn đề → giải thích → kết

---

## 11. Những điểm cần xác nhận thêm

Có những chi tiết tôi chưa thể kết luận chắc từ khung hình, nên cần quyết định trước khi làm:
- Phần mềm 3D và 2D cụ thể (Blender hay Unreal/Unity).
- Nhân vật có rig 3D thật hay chỉ là sprite phẳng. Tôi nhận định là sprite 2D.
- Cấu hình máy (GPU) để quyết định EEVEE hay Cycles.
- Ngôn ngữ giọng đọc (Anh hay Việt) và chủ đề video đầu tiên.
