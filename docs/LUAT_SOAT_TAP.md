# Luật rút ra từ soát tập và góp ý (áp dụng cho MỌI series)

Chủ kênh chốt 2026-12-30: mỗi lỗi tìm ra hay góp ý phải ghi thành luật (và test nếu máy kiểm được) để tập sau không mắc lại.
Tập đã dựng xong thì không render lại; dùng nó làm mẫu tìm lỗi. **Thêm lỗi mới vào đây ngay khi tìm thấy.**
Cột "Máy kiểm": `T` = `tests/test_luat_soat_tap.py`, `K` = `python engine/kiem_video.py <series> <tập>`, `—` = người soát (Claude) xem khung.

| # | Luật | Lỗi đã gặp | Máy kiểm |
|---|---|---|---|
| 1 | Màu và ánh sáng: nắng xiên có bóng đổ, hậu cảnh mờ, màu nền dịu hơn màu nhân vật; mặt nhân vật luôn sáng, không xám | 3D tập 1 phẳng, chấm mù thua kênh gốc | — |
| 2 | Bối cảnh đổi liên tục, có chiều sâu (tiền cảnh, giữa, xa); một nơi không lặp quá lâu | 3D tập 1 chỉ 9 nơi, tường song song khung | — |
| 3 | Nhân vật và đám đông có mặt mũi, mỗi người một kiểu; không dùng khối cọc làm khán giả | Sân vận động toàn hạt tròn | — |
| 4 | Biểu cảm đổi theo lời (cười, khóc, toát mồ hôi, giận, ngạc nhiên); không há miệng "O" khi không nói; người không nói không mấp máy môi | Cảnh mẹ nói mà con há miệng | — |
| 5 | Máy quay không chỉ nhìn thẳng: hai cảnh liền nhau khác kiểu (vòng, đẩy, lùi, thấp, cao, lia, qua vai, soi cận) | Gần hết cảnh chính diện ngang tầm mắt | T |
| 6 | Chuyển cảnh và hiệu ứng có chủ đích (lia nhanh khi đổi nơi vội, phóng giật khi bất ngờ, khép tròn khi hết đoạn; vệt tốc độ, va chạm); không dùng một kiểu cho mọi chỗ | Chỉ cắt thẳng, gần như không hiệu ứng | — |
| 7 | Số, nhãn bật ra không được đè lên mặt ai | "-1 kg" che mặt mẹ | T |
| 8 | Chữ trên biển, bảng (đồ vật trong cảnh) không bị người hay quạt che | Biển "5.000.000" bị lưng che, quạt cắt phép tính | — |
| 9 | Đồ cầm tay phải nằm trong tay; đồ lời kể nhắc tới phải thấy được | Dép như kẹp tóc; dây buộc cổ tay không hiện (bị đẩy khỏi khung) | T |
| 10 | Lời nói "gọi vọng", "gọi điện" thì người gọi không đứng cùng phòng | Mẹ "gọi vọng lên" mà đứng ngay đó | — |
| 11 | Kết êm: câu hỏi cho người xem, giữ hình, nhạc nhỏ dần | Kết đột ngột; 3D tập 1 không có câu hỏi | T |
| 12 | Không khoảng lặng quá 0,8 giây, không vỡ tiếng, đúng khổ hình của series | — | K |
| 13 | Đã xếp lịch thì phải có tiêu đề, mô tả, từ khoá | Thiếu từ khoá lúc đầu | T |
| 14 | Làm và đăng đúng thứ tự số tập | Làm tập 5 khi chưa có tập 4 | — |
| 15 | (Chủ kênh đổi 2026-12-31) Không cần giám khảo chấm mù: Claude tự xem khung thật, so với kênh mẫu bằng mắt, thấy đạt và đẹp thì render; chỗ còn kém vẫn phải nói thật | Nhiều vòng chấm mù làm chậm render cả ngày | — |
| 16 | Bối cảnh không viền đậm (viền chỉ cho nhân vật); vật liệu có vân và hoạ tiết; kiến trúc thật (cánh tủ, tay nắm, rèm, khung cửa, ảnh, đèn); đồ nhỏ đúng sinh hoạt | Bếp cũ: khối trơn viền đen, tường một màu cam | T |
| 17 | Nền cho nhân vật 2D (series/3D_3D/do_nen.py): màu đậm, nắng gắt, cạnh bo tròn, nhiều lớp sâu (đồ trước, phòng, cửa sổ, phố xa); dựng ảnh nền chất lượng cao cho từng góc máy; ghép nhân vật rồi xem cả toàn, trung, cận | Nền đầu tiên: khối trơn, màu nhạt, người dùng yêu cầu đẹp hơn | — |
| 18 | Làm theo đúng thứ tự trong docs/QUY_TRINH_THIET_KE.md, mỗi bước so với Ricks Clips loại 2D trên 3D | Cảnh phố dựng gộp cả nền lẫn nhân vật, nền chưa đạt | — |
| 19 | Nền ngoài trời phải nhìn dọc có điểm tụ; không xếp nhà ngang song song ống kính như phông; cây có lá | Phố đầu tiên: phẳng, cây cục tròn, màu bạc | — |
| 20 | Nhân vật treo ngược hay nằm ngang thì nghiêng đầu cho mặt đọc được (khoảng 110°), không để mặt lộn hẳn | Tóc nằm dưới trông như râu, ba vòng chấm đều chê | — |
| 21 | Đồ vật chính (dép, điện thoại) phải nhận ra ngay ở cỡ nhỏ | Dép vẽ bầu dục trông như tai nghe, rồi như quyển sách | — |
| 22 | Lời nói gì thì hình có nấy ("chảy nước mắt" phải thấy nước mắt); một cảnh cận không giữ quá 1,5 giây mà không đổi cỡ, chèn phản ứng hoặc đổi dáng lớn | Cảnh Khang cười đứng yên 3 giây, không có nước mắt | — |
| 23 | Người đứng phải nhún, nhảy, rung theo lời; không chỉ đổi mắt và miệng | Giám khảo: nhân vật đứng như tượng | — |
| 24 | Loé trắng tối đa 2–3 khung và không xoá mất hình; chữ số bật ra to ngay rồi biến đi | Loé bạc cả hình đúng nhịp chốt, "3 KG" hiện bé tí | — |
| 25 | Sau khi trộn tiếng động phải đo đỉnh tiếng (dưới −1 dB) | Đỉnh +0,6 dB, vỡ tiếng | K |
| 26 | Đồ phía trước (bàn, bát) không che mặt người đang nói; nâng chỗ đứng hoặc đổi chỗ | Bếp: con ngồi giữa bàn bị tô canh che miệng, mèo nằm dưới gầm không thấy | — |
| 27 | Người bay, xoay, rơi không ra khỏi khung: xoay quanh giữa thân, máy để rộng khi người đang xoay | Con xoay quanh bàn chân nên chúi xuống sau phụ đề; máy cận đuổi theo cắt mất người | — |
| 28 | Góc máy riêng cho đồ vật vẫn phải thấy trọn người đang nói đứng cạnh | Tiệm đồ chơi: chỉ thấy tủ kính, nhân vật lấp ló ở mép | — |
| 29 | Người đứng ngoài cú cận bị mép khung cắt dở thì giấu (tính cả cú đẩy máy) | Nửa mặt bạn học thò ở mép | — |
| 30 | Dựng xong dàn cảnh phải xem khung của MỌI câu trước khi chấm hay render | Xem đủ 134 câu mới lộ lỗi ở bếp, sân vận động, tiệm | — |
| 31 | Người đang đi, bay, vọt lên thì máy cận phải bám theo tới hết cú, kể cả cảnh cận đầu câu | Cắt cận rồi đứng yên, đầu nhân vật lọt ra mép trên | — |
| 32 | Người bay, xoay, rơi phải cử động chân tay theo kiểu bay và còn bóng dưới sàn (càng cao càng nhạt) | Người bay như hình dán: dáng đứng bê lên rồi xoay, không bóng | — |
