# Quy trình thiết kế một video (người dùng chốt 2026-12-30)

Áp dụng cho **cả video ngắn và video dài**, mọi series. Đi **đúng thứ tự**; bước trước chưa đạt thì chưa làm bước sau.

**Mốc so sánh:** kênh Ricks Clips, và **chỉ những video có nhân vật 2D trên bối cảnh 3D** (ví dụ `e9NoHjAXYIY`, `7xS87iActkU`). Không lấy video người 3D gần như thật của kênh này làm mốc.

**Cách so:** đặt khung của mình cạnh khung mốc cùng cỡ, cùng loại cảnh (toàn/trung/cận, trong nhà/ngoài phố), nhìn thật rồi ghi ra từng chỗ còn kém. Chuyển động và máy quay phải so bằng đoạn phim, không so bằng ảnh tĩnh.

| Bước | Làm gì | Phải soi |
|---|---|---|
| 1. Bối cảnh | Dựng nền trước, chưa đặt nhân vật | Chiều sâu và phối cảnh (đường/sàn chạy vào xa, không xếp ngang như phông), nhiều lớp trước–giữa–xa, nắng và bóng rõ, màu đậm không bạc, đồ vật có chi tiết và đúng đời sống, mỗi cảnh một góc nhìn mạnh |
| 2. Nhân vật | Thiết kế dàn nhân vật | Nhận ra ngay từng người, dáng đầu–thân–tay chân, viền, khối sáng tối, ăn ánh sáng của nền, đủ góc quay người |
| 3. Biểu cảm và chuyển động | Diễn xuất | Tự nhiên: có lấy đà và trả đà, không đứng cứng, không lặp máy móc; mắt, mày, miệng khớp lời; người nghe phản ứng; tay cầm đồ thật |
| 4. Hiệu ứng, chuyển cảnh, máy quay | **Quyết định video có chuyên nghiệp hay không** | Đổi góc theo lời, lia/đẩy/kéo có chủ đích, cận đồ vật và góc cao/thấp, chuyển cảnh khớp chuyển động, hiệu ứng va chạm, tốc độ, gió, chữ; không cú máy nào đứng chết |
| 5. Soát tổng thể | Ghép đủ rồi xem lại từ đầu đến cuối | Các phần có ăn nhau không, có che mặt, lỗi ghép, nhịp, tiếng; Claude tự xem, so bằng mắt với mốc rồi quyết (chủ kênh bỏ chấm mù, 2026-12-31) |
| 6. Bổ sung của Claude | Người dùng cho phép thêm khi thấy thiếu | Xem dưới |

## Mỹ thuật của bối cảnh (người dùng giao Claude quyết, 2026-12-30)
| Yếu tố | Luật |
|---|---|
| Phối màu | Mỗi cảnh một tông chủ (khoảng 60%), một tông đối (30%, thường là trời hoặc tường đối diện), một màu nhấn (10%) dành cho thứ cần nhìn. Không để mọi thứ cùng rực như nhau |
| Tách nhân vật | Nền chỗ nhân vật đứng phải êm và nhạt hơn nhân vật; không đặt biển chữ, đồ nhiều màu ngay sau đầu |
| Sáng tối | Một nguồn nắng chính ấm, bóng ngả lạnh; có cả vùng sáng nhất và tối rõ, không bạc đều; cháy trắng là lỗi |
| Bóng đổ | Mọi vật chạm đất đều có bóng; bóng dài, mềm ở mép, cùng một hướng với bóng nhân vật |
| Chiều sâu | Ba lớp trước–giữa–xa; càng xa càng nhạt và ngả xanh (sương); máy gần thì hậu cảnh nhoè vừa đủ còn nhận ra |
| Ánh loá | Loá nhẹ ở đèn, cửa kính, mép trời sáng |
| Chỉnh màu | Một bảng chỉnh chung cho cả nền và nhân vật sau khi ghép: ấm vùng sáng, lạnh vùng tối, tối nhẹ bốn góc |
| Chất liệu | Mặt đất và tường gần máy phải có vân, sỏi, vết; đồ lặp lại phải đổi màu, cỡ, kiểu |
| Bố cục | Đường dẫn mắt chạy về chủ thể; chừa khoảng thở cho nhân vật và chữ |

## Tự cập nhật luật (người dùng yêu cầu, 2026-12-30)
Cứ có cải tiến hay nâng cấp nào làm video tốt hơn thì **tự ghi ngay vào đây**, không chờ nhắc, để video sau hoàn thiện hơn. Lỗi thì ghi vào `docs/LUAT_SOAT_TAP.md`.

## Cách làm đã chứng minh hiệu quả
| Ngày | Bước | Cách làm | Ở đâu |
|---|---|---|---|
| 2026-12-30 | 1 | Nền dựng một ảnh cho mỗi góc máy nên dùng nhiều mẫu và ánh sáng hắt; chỉ lớp che phía trước xuất riêng | `series/3D_3D/do_nen.py` |
| 2026-12-30 | 1 | Ngoài trời: nhìn dọc phố có điểm tụ; mặt tiền lõm thấy đồ bên trong đúng loại tiệm; mái hiên, biển vẫy, cửa sổ mỗi ô một kiểu, dây cờ; cây ghép từ chùm lá | `series/3D_3D/nen_pho.py` |
| 2026-12-30 | 1 | Trong nhà: đồ bo tròn, sàn ván, rèm, cửa sổ lớn thấy phố và trời, đồ ăn có chi tiết | `series/3D_3D/nen_bep.py` |
| 2026-12-30 | 1 | Sương theo khoảng cách, loá nhẹ, ấm sáng lạnh tối, tối bốn góc; trời nhạt hơn nhà | `do_nen.haze`, `series/3D_3D/ghep.py` |
| 2026-12-30 | 2 | Nhân vật ăn nắng của cảnh: viền sáng phía nắng, mảng tối phía khuất, bóng chân và bóng đổ | `series/3D_3D/ghep.py` |
| 2026-12-30 | 2 | Tay áo liền thân; bàn tay gọn (nắm, xoè, chỉ); đầu không che tay; đứng dồn một chân, không đối xứng | `series/3D_3D/nhan_vat.py` |
| 2026-12-30 | 2 | Đủ góc và dáng: thẳng, 3/4 hai bên (tai, mắt, ngực đổi theo), ngồi, đi, chạy | `series/3D_3D/nhan_vat.py` |
| 2026-12-30 | 2 | Mỗi cảnh một bộ ánh sáng cho nhân vật (bếp, phố, chiều, đêm): hướng viền, màu khuất, màu phủ | `ghep.ANH_SANG` |
| 2026-12-30 | 2 | Trước khi dùng trong cảnh: xem bảng dáng và bảng ánh sáng | `series/3D_3D/docs/thu_pho/thu_dang.py` |
| 2026-12-30 | 3 | Diễn xuất theo mốc thời gian: lấy đà rồi vươn quá một chút, co giãn, đầu trễ theo thân, mắt đảo, chớp, nhịp thở | `series/3D_3D/dien.py` |
| 2026-12-30 | 3 | Mỗi câu đổi mặt hoặc dáng 0,5–1 giây một lần theo đúng chữ; người nghe cũng phản ứng; vật trong cảnh (gió, lá, chữ số) ăn theo lời | `series/3D_3D/docs/thu_pho/thu_dien.py` |
| 2026-12-30 | 3 | Soát chuyển động bằng dãy khung liên tiếp và soát khung hình ở lúc lắc mạnh nhất: không ai bị che mặt hay cắt mép. Đổi góc máy phải render lại nền của góc đó | `series/3D_3D/docs/thu_pho/goc.json` |
| 2026-12-30 | 4 | Máy quay không đứng yên: đẩy vào mặt đúng từ nhấn, kéo ra, lia theo người, nghiêng nhẹ, rung khi va; mở đầu sát mặt rồi giật ra toàn cảnh | `series/3D_3D/may_quay.py` (`May`) |
| 2026-12-30 | 4 | Nền render to hơn khung (1,4–2 lần, biến `NEN_TO`) để phóng vào vẫn nét; nhân vật vẽ lại đúng cỡ | `series/3D_3D/do_nen.py`, `ghep.py` (`may=`) |
| 2026-12-30 | 4 | Chuyển cảnh có hướng theo vị trí: lao xuyên vào người sắp nói, lia ngang hoặc lia lên tới người kế; không cắt thẳng | `may_quay.lia`, `nhoe_tam` |
| 2026-12-30 | 4 | Hiệu ứng ăn theo sự việc: tia tốc độ, gân giận, ửng đỏ, loé khi va, chữ nảy, lá tiền cảnh; mỗi cái có tiếng động đi kèm | `series/3D_3D/docs/thu_pho/thu_may.py` |
| 2026-12-30 | 4 | Phụ đề cụm tối đa 4 chữ, tô vàng chữ đang đọc, đặt dưới không che mặt | `may_quay.moc_chu`, `phu_de` |
| 2026-12-30 | 4 | Ghép bằng 4 tiến trình song song (13,6 giây phim mất khoảng 165 giây) | `thu_may.py` |
| 2026-12-31 | 5 | (Đã bỏ theo chủ kênh) Chấm mù hai giám khảo; từ nay tự xem khung thật rồi quyết | — |
| 2026-12-31 | 5 | Nền làm dịu (mờ nhẹ, bớt màu) và có vật chuyển động (chim bay) cho nhân vật nổi | `ghep.diu`, `thu_may.chim` |
| 2026-12-31 | 6 | Dựng cả tập từ dữ liệu: mỗi câu khai ai, đứng đâu, dáng, mặt, máy; máy tự đóng khung theo hình thật. `python dung.py <tập> xem` để soát mọi câu (gần 4 phút) trước khi render | `series/3D_3D/dung.py`, `<tập>/dan_canh.py`, `bo/*.json` |
| 2026-12-31 | 3 | Người không bao giờ đứng yên: tay đung đưa, khoảng 1 giây nhún một cái, khoảng 0,6 giây đổi hướng người hoặc dáng tay | `nhan_vat.draw(song=)`, `dung.lam_dong` |
| 2026-12-31 | 4 | Vật lời kể nhắc tới phải thấy và động: quạt quay, vệt gió theo người bay, bạn cùng lớp ngước nhìn | `dung.quat_quay`, `dung.vet_bay`, `ep01/dan_canh.lop_hoc` |
| 2026-12-31 | 3 | Bay có kiểu riêng (trôi, vọt, xoay, rơi): chân đạp, tay quạt; tay đang cầm đồ thì giữ; bóng dưới sàn mờ dần theo độ cao | `nhan_vat.troi_dang`, `ghep.compose` |
| 2026-12-31 | 4 | Khung rộng chuyển tới rồi vẫn trôi vào; máy cận bám theo người đang di chuyển; câu dài chen cảnh cận phản ứng của người nghe | `dung.may_quay` |

## Bổ sung (Claude đề xuất, theo bước 6)
- **Trước bước 1: kịch bản và bảng phân cảnh.** Mỗi câu đọc ghi sẵn góc máy, hành động, biểu cảm; 3 giây đầu phải là cảnh mạnh nhất. Nền chỉ dựng theo các góc trong bảng này.
- **Tiếng** (làm cùng bước 4, soát ở bước 5): giọng không có khoảng lặng dài, nhạc nền, tiếng động khớp hành động, miệng khớp tiếng.
- **Đóng gói:** phụ đề (video ngắn), thumbnail, tiêu đề, mô tả, từ khoá, đoạn kết có câu hỏi.
- **Thời gian render:** đo trước khi chốt cách làm, để một tập không vượt quá khả năng máy.
- **Ghi lỗi thành luật:** mỗi lỗi tìm ra ở bất kỳ bước nào ghi vào `docs/LUAT_SOAT_TAP.md`.

## Còn thiếu (cập nhật khi tìm ra, xoá khi đã làm)
- Phụ đề canh giờ theo ước lượng, chưa theo đúng từng tiếng của giọng đọc.
- Nền là ảnh tĩnh phóng và lia, chưa có chiều sâu thật khi máy di chuyển.
- Chưa có khớp miệng cho câu thoại của nhân vật; dáng đi, chạy chưa được thử trong cảnh.
- Đoạn mẫu vẫn kém Ricks (2026-12-31): giám khảo chê nhiều nhất là diễn xuất và máy quay. Nhân vật vẽ bằng mã chỉ có tư thế cố định rồi chuyển, không có hoạt hình vẽ tay theo từng hành động (vẽ, đi, ngã, xoay).
- Người bay đã có chân tay cử động và bóng sàn, nhưng thân vẫn phẳng, chưa đổi góc nhìn.
- Lúc máy đang chuyển cảnh còn vài mảng người khác ló ở mép khung.
- Đoạn Ricks dùng để so là video dọc; cần tìm đoạn ngang để so bố cục và máy quay cho video dài.
