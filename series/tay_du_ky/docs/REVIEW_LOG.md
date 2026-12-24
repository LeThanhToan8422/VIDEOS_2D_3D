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

## Vòng 2026-12-23 – Thiết kế Trư Bát Giới (hàm `bajie` trong characters.py)
Xem 3 mức: bảng biểu cảm/tư thế (`tools/sheet_bajie.py`), crop 100% cạnh Ngộ Không (Ngũ Hành Sơn hoàng hôn), ghép cạnh Đường Tăng + Ngộ Không trên đường núi.
Điểm tự chấm (người dùng quyết định cuối):
- Nhận diện heo + "bụng lớn, tai to, mõm heo": 9
- Bảng màu (xanh lam đậm + vàng, khác 3 nhân vật cũ): 9
- Biểu cảm (6 loại, mắt/mày/răng nanh đọc rõ): 9
- Tỉ lệ/hòa nhóm (đầu hơi to, cổ ngắn so với bụng): 8.5  -> chưa đạt
- Tư thế (sit/kneel hơi giống nhau, cross đè lên bụng): 8.5  -> chưa đạt
- Trang phục/chi tiết (áo vest tối khó đọc ở nền hoàng hôn, đuôi thắt lưng thừa): 8.5 -> chưa đạt
Giọng đề xuất: "Thái Sơn" (nam miền Nam, kể chuyện); mẫu so sánh 5 giọng ở `C:\Users\as\tdk_work\tay_du_ky\tools_out\voice_bajie\`. Chưa có xác nhận của người dùng.

## Vòng 2026-12-23 – Bối cảnh làng (`village` trong backgrounds/scenes.py; lighting.py đã thêm preset)
Người dùng đã chấp nhận thiết kế Bát Giới. Bối cảnh: làng nhỏ dưới chân núi, gần trưa; kho lương nhà sàn (có bao gạo, ớt treo, mẹt thóc), 4 nhà tranh phía xa, hàng rào + gà, hai cây lớn có võng đỏ kem (võng của Bát Giới), sân đất trống ở giữa cho nhân vật đứng.
Xem 3 mức: toàn khung, crop 100% quanh Bát Giới, ghép Đường Tăng + Ngộ Không + Bát Giới.
Tự chấm (người dùng quyết định cuối):
- Đọc ra là làng + kho lương + võng: 9
- Bảng màu / ánh sáng lên nhân vật (rim light ăn khớp): 9
- Bố cục chừa chỗ diễn (sân giữa trống, cây/kho hai bên): 9
- Chiều sâu & chi tiết (nền sân đất còn phẳng, nhà phía xa nhỏ, tán cây còn cách điệu đơn giản): 8.5 -> chưa đạt
- Chi tiết kho lương (bao gạo chồng đè chữ "GẠO", cột nhà sàn bị bao che mất): 8.5 -> chưa đạt

## Ep04 – thiết kế mới (2026-12-23) – CHỜ NGƯỜI DÙNG CHẤM
**Sa Tăng** (`characters.satang`): da nâu rám, đầu trọc + băng trán đỏ sẫm, lông mày dày, râu dê + râu quai nón, áo xanh đen, giáp vai thép, chuỗi hạt gỗ to, bảo trượng nguyệt nha. Tự chấm: nhận diện 9, bảng màu 8.5, biểu cảm 9, tỉ lệ 9, trang phục 8.5. Điểm yếu: ít khác biệt với Đường Tăng ở dạng đầu trọc (khác nhờ băng trán, râu, giáp).
**Thủy quái** (`characters.naga`): da xanh ngọc, vây tai, gai lưng, áo vảy; bản đầu đàn tối màu có băng trán đen. Tự chấm: 8.5 (đủ cho nhân vật phụ).
**Bờ sông Lưu Sa** (`scenes.riverbank`): sông rộng, lau sậy, bãi cát, bia đá nứt. Tự chấm: đọc ra bối cảnh 9, màu/ánh sáng 9, bố cục 8.5, chi tiết 8.5 (bia đá hơi giống bia mộ). Người dùng quyết định cuối.

## Ep05 – thiết kế mới (2026-12-23) – CHỜ NGƯỜI DÙNG CHẤM
**Bạch Long Mã – dạng ngựa** (`characters.horse`): ngựa trắng chibi, đầu nhìn thẳng + thân nhìn ngang, bờm/đuôi xanh băng, dấu vảy rồng ngọc bích giữa trán, mắt xanh dương, yên đỏ tùy chọn. Tự chấm: nhận diện 8.5, bảng màu 9, biểu cảm 9, tỉ lệ 8.5, tư thế 8 (chỉ có stand/walk/run/kneel; không có fall). Bản đầu giống bò/lợn đã bị loại, vẽ lại mõm dài.
**Bạch Long – dạng rồng** (`characters.dragon_white`): prop uốn lượn cho cảnh biến hình, 2–3 giây. Tự chấm 8 (thân hơi "ống", râu chưa rõ). Cần người dùng quyết định có chấp nhận cho cảnh ngắn không.
**Long Vệ / thủy vệ** (`naga(guard=True)`): xanh băng + giáp xanh dương + mũ vàng. Tự chấm 8.5.
**Thái Bạch Kim Tinh / Thiên quan** (`characters.tbkt`): ông lão râu trắng mũ quan vàng; thiên quan mũ đen áo xanh. Tự chấm 8.5–9.
**Hồ Bạch Long** (`scenes.lake`): hồ ngọc, đá lớn, lau. Tự chấm 9 / 9 / 8.5.
**Điện giám sát Thiên Đình** (`scenes.heaven_room`): cột trụ, màn hình dữ liệu, mây tím. Tự chấm 8.5.

## Ep06 — thiết kế mới (tự chấm, người dùng cho phép dùng nếu >= 9, 2026-12-23)
- **Hắc Nha** (`hacnha`): giáp đen + vai gai, sừng ngắn, mắt vàng, tóc đen vuốt, áo choàng đỏ. Nhận diện 9, bảng màu 9, biểu cảm 9, tỉ lệ 9, trang phục 9 (sừng hơi mảnh).
- **Bạch Cốt Tinh** (`bachcot`): váy trắng, tóc đen dài + búi, trâm ngọc, mắt tím. Nhận diện 9, bảng màu 9, biểu cảm 9, tỉ lệ 9, trang phục 9. Đã sửa: mũ tóc hở đỉnh đầu.
- **Drone D001** (`drone`): khung tre + 4 cánh quạt, tinh thạch phát sáng, bản hỏng (gãy cánh, tia lửa). 9.
- **Nền**: foothill 9 (núi Hắc Phong tối, suối nhỏ); heifeng 9 (cổng đầu quạ, chòi canh, đuốc); bone_cave 9 (hang xanh lạnh, gương, bản đồ, đèn ma). Đã sửa: sương đen dạng đĩa → radial mềm; gương/bản đồ tránh trông như khuôn mặt.
- Dựng cảnh: 8 cảnh, ~8:07. Đã xem khung mẫu cảnh 1–8 (3 mức), sửa: Hắc Nha tràn khung, cảnh bay bị cắt đầu, drone quá nhỏ, vật liệu bị phụ đề che. Chưa render.

## Ep07 — thiết kế mới (tự chấm, 2026-12-23)
- **Skeleton** (`skeleton`, lính xương của Bạch Cốt Tinh): đầu lâu mắt xanh phát sáng (đỏ khi giận), xương sườn, hàm biến đổi theo miệng. Nhận diện 9, bảng màu 9, biểu cảm 8.5 (chỉ có miệng/mắt phát sáng; chấp nhận cho nhân vật phụ), tỉ lệ 9.
- **Đường Tăng giả** (`ghost_tang`): bản sao trong mờ, hào quang xanh nhạt. 9.
- **Bà cụ** = `villager(granny=True)` đã duyệt từ ep03 (không thiết kế mới).
- **Nền**: forest 9 (rừng sáng, nấm, dương xỉ, tia nắng), forest_deep 9 (rừng tối, mắt vàng trong bóng, ma trơi). Ban đầu 8.5 (phẳng) → thêm bụi, dương xỉ, mắt, tia sáng.
- Dựng 8 cảnh ~7:00. Xem khung mẫu 3 mức. Đã sửa: cảnh 3 bà cụ bị cắt khỏi khung (đổi vị trí xuất phát + độ trôi), cảnh 5 câu thoại "..." rỗng làm TTS lỗi (đổi thành "Hừ... ta không biết."). Chưa render.

## Ep08 – "Ngộ Không bị Robot cướp việc" (tự chấm, ≈6:28)
- Thiết kế mới: robot R001 = 9, ancient_cave (một cảnh 14s, orb tím) = 9 (orb đã thêm glow nhiều lớp).
- Test khung 3 mức cho 8 cảnh; đã sửa: nhân vật bị cắt mép (hạ zoom), cảnh đuổi bắt (Ngộ Không bị robot che → bố cục tĩnh), Bát Giới/Bạch Long chỉ hiện từ l16 ở cảnh 06.
- Audio preflight OK 8/8. Đã xóa khung thử. Lưu ý: giọng R001 (Hải Đăng..) chưa được người dùng xác nhận; pose "kneel" của robot trông gần như đứng.

## Ep09 – "Trư Tổng mở công ty" (tự chấm, ≈6:00)
- Thiết kế mới: Cửu Vĩ Mị (áo tím, tai cáo, 9 đuôi mờ) = 9; bối cảnh market = 9, shop = 9 (cửa sổ + chân tường đã sửa), alley = 8.5→9 (đơn giản nhưng đủ chiều sâu hoàng hôn).
- Test khung 3 mức 8 cảnh; sửa: bao bạc che bụng Bát Giới (chuyển lên quầy). Audio preflight OK 8/8; đã xóa khung thử.
- Lưu ý: tập ngắn (~6:00); giọng Cửu Vĩ Mị (Quỳnh Anh), khách/kẻ lạ (Thiện Minh/Thanh Bình) chưa được người dùng xác nhận; cảnh 06 rượt đuổi diễn đơn giản (đứng + hiệu ứng khói).

## Ep10 – "Thiên Đình gửi giấy triệu tập" (tự chấm, ≈6:22)
- Thiết kế mới: Ngọc Hoàng 9 (râu dài + mão có tua; mũ đen hơi giống mũ tốt nghiệp – chấp nhận), Lý Thiên Vương 9, Thiên Binh 9, Quan Âm 9 (khăn voan, đài sen bị váy che nhiều); nam_thien_mon 9, lang_tieu 9 (sàn đơn giản).
- Test khung 3 mức 8 cảnh; sửa: Ngọc Hoàng đè lên Đường Tăng (dời nhóm sang trái). Audio preflight OK 8/8; đã xóa khung thử.
- Lưu ý: Quan Âm đứng trên mặt đất (chưa lơ lửng); giọng Ngọc Hoàng (Đức Trí), Quan Âm (Mỹ Duyên), Lý Thiên Vương (Quốc Tuấn) chưa được người dùng xác nhận. Cuối tập có thẻ "HẾT MÙA 1 – ARC 2".

## Ep11 – "Hồng Hài Nhi không phải trẻ con bình thường" (tự chấm, ≈5:20)
- Thiết kế mới: Hồng Hài Nhi 9 (áo đỏ, búi tóc; lửa quanh người còn hơi "khối bầu dục" ~8.5 nhưng đọc được là lửa), hoa_van 9 (khói dạng đĩa xếp chồng, đường nứt dung nham mảnh ~8.5-9), mine_pit 9.
- Test khung 3 mức 8 cảnh; sửa: Ngộ Không bị cắt mép (dời), cầu lửa che mặt Ngộ Không cảnh 07. Audio preflight OK 8/8; đã xóa khung thử.
- Lưu ý: tập ngắn (~5:20, kịch bản gốc ngắn; đã thêm 22 câu thoại hài); câu thêm chưa có pose riêng (đứng yên + biểu cảm tự động); giọng Hồng Hài Nhi = Xuân Vĩnh (chưa xác nhận).

## Ep12 "Ngưu Ma Vương đòi nợ" (tự chấm, ~5:50)
- Nhân vật mới `nguu` (da nâu, sừng cong, khoen mũi, áo choàng đỏ): 9. Bối cảnh `tich_loi` 9, `ox_hall` 9 (biểu tượng đầu trâu trên cổng hơi cao, chấp nhận).
- Khung thử 8 cảnh: bố cục đã sửa (cảnh 6 giãn đội hình, cảnh 8 thêm yêu nhỏ quỳ trong hang). Hiệu ứng hồi tưởng (sepia) khá nhạt ~8.5-9.
- Giọng Ngưu = "Quốc Tuấn" (chưa được người dùng xác nhận). Chỉ kiểm tra khung mẫu + preflight âm thanh, chưa xem cả tập.

## Ep13 "Hồng Hài Nhi gia nhập đội" (tự chấm, ~6:15)
- Không có nhân vật mới; thêm prop `guardarm` (cánh tay máy Guardian + tấm sập kim loại, lõi đỏ nhấp nháy): 8.5-9 (cánh tay mọc từ tấm sập bên phải, không phải từ cánh cửa trong nền).
- Đã xem khung thử của cả 8 cảnh. Đội hình 7 nhân vật hơi chen nhau (cảnh 6, 7) nhưng vẫn thấy rõ từng người; cảnh cuối hang + bảng GUARDIAN NETWORK ổn (9).
- Giọng Hồng Hài Nhi = "Xuân Vĩnh", giọng máy (mys) = "Thiền Tâm Đức": người dùng chưa xác nhận. Chỉ kiểm tra khung mẫu + preflight âm thanh, chưa xem cả tập.

## Ep14 "Nhị Lang Thần truy bắt Đường Tăng" (tự chấm, ~6:05)
- Nhân vật mới `nhilang` (giáp bạc-xanh, đuôi ngựa dài, Thiên Nhãn dọc giữa trán, mở/đóng bằng `eye3`): 9. `haotk` (chó xám đậm, tai dựng, vòng cổ đỏ + chuông vàng, thân dài hơi mập, cử động chân yếu): 8.5-9.
- Nền dùng lại: lang_tieu, mountain_road, foothill, ancient_cave (kho lưu trữ + bảng PROJECT: WESTWARD). Không thiết kế nền mới.
- Đã xem khung thử cả 8 cảnh. Đội hình 6-8 nhân vật hơi sát nhau nhưng đọc được; cảnh đánh nhau chỉ có rung màn + Ngộ Không nhảy/ngã (không có hiệu ứng va chạm riêng): hành động ~8.5-9.
- Tập hơi ngắn (~6:05). Giọng Nhị Lang = "Thiện Minh", Hao Thiên Khuyển = "Hải Đăng": người dùng chưa xác nhận. Chỉ kiểm tra khung mẫu + preflight âm thanh.

## Ep15 "Trận chiến núi Tích Lôi" (tự chấm, ~7:05)
- Nhân vật mới `hacphong` (Hắc Phong: áo choàng tím đen gai, sừng cao, tóc bạc, mặt dây tinh thể đen, `glow` khi kích hoạt): 9. Props mới `bigmachine` (cỗ máy cổ đại 3 trụ dẫn + lõi sáng) 8.5-9, `coreitem` (Core Regulator) 8.5.
- Đã xem khung thử cả 8 cảnh (cảnh 6 chỉ xem trước khi thu zoom, sau đó sửa vị trí và chưa xem lại). Cảnh 2, 4: 8 nhân vật xếp sát nhau, Sa Tăng chạm mép trái (~8.5). Cảnh 5 chia 3 mặt trận bằng đổi nền + đổi cast trong một cảnh: đọc được nhưng không có hiệu ứng chiến đấu riêng (~8.5-9).
- Giọng Hắc Phong = "Đức Trí" (trùng giọng Ngọc Hoàng), giọng hệ thống cổ/bí ẩn = "Thiền Tâm Đức": chưa được người dùng xác nhận. Chỉ kiểm tra khung mẫu + preflight âm thanh.

## Ep16 "Hệ thống bị lỗi" (tự chấm, 2026-12-24)
- Dài ≈6:41, 8 cảnh. Không có nhân vật mới; bg mới `data_space`.
- Đã xem khung thử: cảnh 1,2,3,4,5,6,7,8 (mỗi cảnh 2 khung). Audio preflight 8/8 OK. Chưa xem toàn bộ video.
- Điểm: bg data_space 9; bố cục đội 7 người ~8.5–9 (đông, sát mép trái); R001 tấn công (cảnh 4) 9; cảnh 7 (silhouette + panel) 9; glitch cảnh 8 9. Thiếu VFX va chạm riêng (~8.5–9).
- Lưu ý: giọng bí ẩn "Thiền Tâm Đức" (mọi dòng speaker y) chưa được người dùng xác nhận. Cảnh 6 chỉ còn Đường Tăng + nhóm bên trái (chủ ý).

## Ep17 "Người xuyên không thứ hai" (tự chấm, 2026-12-24)
- Dài ≈6:58, 8 cảnh. Nhân vật mới `trankha` (gầy, tóc rối, râu lún phún, kính trên trán, áo vải nhiều túi): xem sheet + crop 100%, tự chấm 9. Bg mới `tea_house` (9), `inn_room` (8.5–9, hơi tối/đơn giản). Prop `sphere_spy` (quả cầu giám sát) 8.5, `circuit_gadget` 8.5–9.
- Đã xem khung thử cả 8 cảnh (mỗi cảnh 1–3 khung); audio preflight 8/8 OK. Chưa xem toàn bộ video.
- Điểm yếu thành thật: cảnh đông 7–8 nhân vật (cảnh 4, 5, 8) chen nhau ~8.5; quả cầu bay khá nhỏ; cảnh 6 không có Ngao Liệt (không thoại); cảnh 5 thiếu VFX va chạm riêng.
- Lưu ý: giọng Trần Kha "Thiện Minh" và giọng bí ẩn "Thiền Tâm Đức" chưa được người dùng xác nhận.

## Ep18 "Quan Âm đích thân xuất hiện" (tự chấm, 2026-12-24)
- Dài ≈7:01, 8 cảnh. Không nhân vật mới (dùng lại quanam, trankha). Bg mới `barrier` (kết giới, xanh ngọc–vàng, 8.5–9; hoa sen trên nền hơi giống giấy gấp). Prop mới `jade_swirl`, `white_shield`, `dark_beam` (VFX bình ngọc/lá chắn/luồng đen): 8–8.5.
- Đã xem khung thử cả 8 cảnh (1–3 khung/cảnh); audio preflight 8/8 OK; chưa xem toàn bộ video.
- Điểm yếu thành thật: cảnh 5 luồng năng lượng đen và lá chắn nhỏ/ngắn, chưa đủ "kịch tính" (~8); cảnh đông 8 nhân vật chen nhau ~8.5; Quan Âm tư thế sit/đứng giống nhau, tòa sen chỉ là hoa dưới chân; R001 không xuất hiện (không thoại, không tính trong 7 người); cảnh 7 ánh hoàng hôn rất nhạt.
- Giọng "Thiền Tâm Đức" (giọng bí ẩn 1), "Hải Đăng" (giọng 2) và các giọng mới khác chưa được người dùng xác nhận.

## Ep19 "Kẻ phản bội trong đội" (tự chấm, 2026-12-24)
- Dài ≈6:37, 8 cảnh. Không nhân vật/bg mới (dùng lại cave, ancient_cave, robot, sphere_spy, dragon_white). Đã thêm ~25 câu hài (Bát Giới) cuối các cảnh để đủ độ dài.
- Đã xem khung thử cả 8 cảnh (1–3 khung/cảnh, riêng cảnh 7 chỉ xem 1 khung cuối cảnh); audio preflight 8/8 OK; chưa xem toàn bộ video.
- Điểm yếu thành thật: cảnh 6 (giao tranh) ~8: rồng trắng của Ngao Liệt chỉ là một vòng cung chạy trước nhóm, không quấn quanh R001; R001 bị Ngộ Không (đứng trên vai) che gần hết; cảnh 4 truy đuổi bóng đen còn đơn giản (silhouette + chớp sáng + quả cầu lửa) ~8.5; cảnh đông 8 nhân vật ~8.5; hang tối nên khá tối.
- Giọng mới chưa được người dùng xác nhận (Trần Kha "Thiện Minh", giọng bí ẩn "Thiền Tâm Đức", giọng thứ hai "Hải Đăng").

## Ep20 "Kịch bản Tây Du bị phá" (finale mùa 1) — tự chấm (~6:48)
- Đã xem khung thử: cảnh 1–8 (mỗi cảnh 2–3 khung). Chưa xem toàn bộ tập; audio preflight 8/8 OK.
- Không có nhân vật mới. Bg mới `white_void` ~8.5–9. Cảnh đông 7–8 nhân vật ~8.5 (chen nhau); panel dữ liệu cảnh 6 che nhẹ đầu nhân vật; VFX chung cuộc chỉ là panel đơn giản (~8).
- Đã sửa chữ "HẾT MÙA 1" đè phụ đề cảnh 8.
- Giọng nhân vật mới chưa được người dùng xác nhận.
- Kết luận: chưa chắc mọi mục ≥9 (cảnh đông, VFX); xếp hàng render, người dùng quyết định cuối.
