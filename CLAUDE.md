# VIDEOS_2D_3D – hướng dẫn cho Claude

Xem `README.md` để biết cấu trúc repo và cách chạy. Engine dùng chung ở `engine/`; mỗi series nằm trong `series/<tên>/`.

## Series hiện tại: "Tây Du Ký: Đường Tăng 4.0" (`series/tay_du_ky/`)
Hài 2D chibi, ngang 1920x1080, 24fps, thoại tiếng Việt (VieNeu-TTS). Ep01 – cảnh 1 (phòng lab) và cảnh 2 (chùa) đã dựng.
- **Đọc trước khi làm:** `series/tay_du_ky/docs/DESIGN_RULES.md` (quy tắc nhân vật + bối cảnh + rubric) và `docs/REVIEW_LOG.md` (kết quả duyệt).
- Claude đóng 2 vai: người thiết kế + người review KHÓ TÍNH, OCD. **Mọi hạng mục phải >= 9/10 mới được dùng/báo đạt; dưới 9 là KHÔNG ĐẠT.** Nhìn ảnh thật ở 3 mức (toàn khung, crop 100%, ghép nhân vật vào cảnh) trước khi chấm, ghi vào REVIEW_LOG.md, báo điểm thật cho người dùng. Điểm của người dùng là quyết định cuối.
- Không tự ý đổi thiết kế nhân vật đã duyệt. Giọng đã chọn: Lê Minh/Đường Tăng = "Adam bựa", tiểu hòa thượng = "Xuân Vĩnh", System = "Minh Đức", Ngộ Không = "Quang Sơn" (người dùng chưa xác nhận giọng).

## Series: "What If" (`series/what_if/`)
- **Đọc trước khi làm:** `series/what_if/docs/DESIGN_RULES.md` (quy tắc **Hybrid PNG + Rig Pycairo – Cách 1** bắt buộc cho mọi nhân vật chính & phụ) và `series/what_if/docs/REVIEW_LOG.md`.
- **Quy tắc nhân vật bắt buộc (người dùng duyệt, 2026-12-26):** Mọi nhân vật (chính và phụ) dùng kiến trúc **Hybrid PNG Sprite (`series/what_if/assets/hair/*.png`, nạp qua `_hair_png()`) + Rig Pycairo sống** (mắt/mày/miệng/5 viseme/tay/chân animate 24fps). Tuyệt đối **không để tóc che mắt**, tóc mai phải ôm gọn má, mỗi nhân vật 1 silhouette tóc riêng biệt.

## Ai duyệt (người dùng yêu cầu, 2026-12-29)
Mọi việc duyệt, review, kiểm tra là của **Claude**; người dùng chỉ theo dõi và nhắn khi có vấn đề. Đừng thêm "việc cần làm" cho người dùng trên văn phòng (trừ việc phải có tay người: cắm điện, đăng nhập lại, đóng chương trình) và đừng dừng lại chờ họ duyệt mẫu: tự xem, tự chấm, làm, rồi báo lại. Vẫn hỏi trước khi xoá dữ liệu hoặc đổi luật/thiết kế họ đã đặt.

Trong hệ thống: nhân viên gặp sự cố thì tự báo **Sếp Claude** (`control.boss_auto_once`), Sếp là người **quyết định cuối** và việc được làm ngay, không giới hạn số lần hỏi (luật ở `series/noi_quy.json` mục `sep`). Người dùng không theo dõi liên tục.

## Quy ước kỹ thuật
- Script vào qua `engine/paths.py` (bootstrap 6 dòng đầu mỗi file). Không hardcode `build/`; dùng `paths.WORK`, `paths.BG_DIR`.
- Khung render tạm ở `C:\Users\as\tdk_work\` (ổ D còn ít chỗ). Xóa khung sau khi ghép xong mp4.
- Windows + Git Bash; Python 3.13 có pycairo/numpy/opencv/Pillow. TTS chỉ trong venv ở `C:\Users\as\tdk01\.venv` (xem README).
- Chỉ gửi nội dung kịch bản (không có thông tin cá nhân) cho dịch vụ TTS. Không tự tắt trình duyệt/lấy cookie người dùng.
- Không xoá dữ liệu của người dùng khi chưa được hỏi (người dùng đã cho phép xoá video01 – đã xoá).

## Quy tắc đã được người dùng duyệt (ep01 cảnh 1–3, 2026-12-23) – giữ cho mọi tập sau
- **Giọng:** chỉ dùng VieNeu local. Luôn chạy `voicefx.tighten_dir(raw, out, tempo=1.08)` rồi mới ghi `dur.json`; không dùng wav thô (60% là khoảng lặng → "sượng", dài ngắn thất thường). Giọng đã chọn được người dùng khen "okie".
- **Nhịp + diễn xuất:** dựng bằng `Timeline` + `acting` (biểu cảm lố, kind theo từng câu thoại); không để khoảng lặng nhiều giây giữa các câu.
- **Cảnh hội thoại mới:** dùng `engine/play.py` (sinh `lines.py` bằng `tools/gen_lines.py`). Hàm render phải ở mức module (Windows spawn không pickle được hàm lồng).
- **Chạy qua đêm:** chỉ dùng `python series/tay_du_ky/tools/run_ep.py epXX` (chạy tiếp được, kiểm tra từng bước, ghi `C:\Users\as\tdk_work\run_epXX.status.txt`). Không dùng chuỗi lệnh shell không kiểm tra lỗi. Trước khi treo máy: thử 1 khung + `audio.py` cho MỌI cảnh. Máy phải tắt chế độ ngủ.
- **Output:** tên không có đuôi phiên bản (`epXX_sceneYY.mp4`, `epXX_FULL.mp4`, `shorts/epXX_short_N.mp4`); bản mới ghi đè bản cũ, không để file thừa.

## Tập đã đăng thì KHÔNG làm lại (người dùng yêu cầu, 2026-12-29)
Tập nào đã đăng hoặc đã hẹn lịch đăng (`series/<tên>/publish/state.json` có `uploaded`/`queued`) thì không render, không sửa, không dựng lại: tốn thời gian và không đăng lại được (trùng). Sửa engine/nhân vật chỉ áp cho tập chưa đăng. `renderq.published()` chặn ở hàng đợi, `run_ep.py` và nút render lại.

**Đã có `epXX_FULL.mp4` thì cũng không sửa / render lại (2026-12-29)**, kể cả chưa đăng và hình có lỗi: chỉ sửa engine để các tập SAU không bị nữa.

**Cảnh đông người (>=5):** `engine/groupshot.py` (play.py tự bật): thoại cắt nhóm 3, góc rộng đầu/cuối xếp 2 hàng, mặt không được che. Không áp cho cảnh đánh/đi lại/bay.

## Quy tắc dựng CẢNH ĐÁNH (người dùng yêu cầu ghi nhớ, 2026-12-24) – áp cho MỌI video sau này
Cảnh đánh phải đạt cảm giác phim hành động, KHÔNG được là "con rối đứng yên + chữ BỐP". Dùng `engine/fightfx.py` (xây trên `engine/action.py`), gắn vào cuối `stage()` bằng `fightfx.hook(S,t,TL,make)`; mẫu chuẩn: `episodes/ep15/scene05/proto_action.py`.
1. **Di chuyển thật:** nhân vật lao, nhảy, né lộn, bị hất văng, đuổi nhau khắp sân khấu; không đứng một chỗ trao đổi đòn. Bay lên trời = **ĐỔI BỐI CẢNH** (`A.sky`/`S['sky']`): mặt đất trượt xuống, hiện trời + mây thị sai, camera đi theo, rồi lao xuống đất (có vết nứt, bụi, đá).
2. **Vũ khí gắn tay** (`A.weapon`): Kim Cô Bổng (`staff`), Đinh Ba (`rake`), Bảo trượng (`shovel`), giáo Nhị Lang (`spear`), thương lửa (`flame`); vung theo đúng tư thế, có vệt quét.
3. **Kỹ năng/chiêu thức có tên** (banner + bars + tint): `skill_giant_staff`, `skill_clones`, `skill_beam`, `skill_whirl`, `skill_quake`, `skill_fire`, `skill_water`, `skill_lightning`; mỗi nhân vật có chiêu riêng hợp tính cách. Mỗi cảnh đánh >= 1 chiêu có tên.
4. **Hiệu ứng:** hit-stop, rung, chớp, chữ, aberration/radial blur, vệt tốc độ ngang/dọc, ảnh mờ (ghost), vết nứt/đá vỡ; **bối cảnh phản ứng** (người xem giật mình, tường nứt).
5. **Camera:** `A.autocam` tự bám các võ sĩ (zoom theo khoảng cách/độ cao); không để nhân vật bị cắt đầu/chân khi bay. Tắt dấu "?" cảm xúc trong lúc đánh.
6. **Chuyển cảnh giữa các scene:** `finalize_ep.py` dùng xfade (0,5s) đổi kiểu; chỉ scene đầu/cuối tập mới mờ từ/đến đen.
7. **Cảnh thoại:** camera đạo diễn tự động `engine/director.py` (cận/qua vai/cắt sang người nghe, whip-pan).
8. Phải tự xem khung thật (toàn khung + crop) và chấm >= 9/10 trước khi render hàng loạt.
**CHÚ Ý: đây mới là nâng cấp PHẦN ĐÁNH NHAU (+ camera thoại + chuyển cảnh). Còn nhiều phần khác cần nâng cấp tương tự (đạo cụ, cảnh đông người, biến hình/rồng, cảnh bay không đánh nhau, hiệu ứng môi trường, mở/kết tập...) – làm tiếp theo yêu cầu người dùng.**

## Lộ trình NÂNG CẤP TỔNG (người dùng duyệt thứ tự, 2026-12-24) – áp cho mọi video; làm theo thứ tự, mỗi phần có bản mẫu cho người dùng duyệt trước khi áp toàn bộ
Đã xong (bản đầu): cảnh đánh (`fightfx`), camera đạo diễn cảnh thoại (`director`), chuyển cảnh xfade.
1. **Cảnh thoại – diễn xuất toàn thân:** người nói bước tới/quay người/chỉ tay/ngã khi sốc, tay chân theo nhịp câu; người nghe phản ứng. Không để thân mình đứng yên.
2. **Cảnh đông người (7–8 nhân vật):** sắp theo tầng sâu (hàng trước to, hàng sau nhỏ + mờ), camera đẩy vào nhóm đang nói, người còn lại phản ứng nhẹ.
3. **Biến hình + rồng:** khói/ánh sáng che chuyển, thân giãn nở; rồng bay có đuôi uốn theo đường bay. Không đổi hình đột ngột.
4. **Cảnh bay không đánh nhau:** dùng `A.sky` (mây thị sai, camera chạy dọc, cưỡi mây).
5. **Hiệu ứng môi trường:** gió (cỏ, áo), bụi, lá bay, nắng xuyên cây, mưa; nền không được "đóng băng".
6. **Đạo cụ:** vẽ chi tiết hơn + tương tác với nhân vật (cầm, ném, vỡ, bay).
7. **Mở đầu / kết tập:** tiêu đề phim động, đoạn "tập trước", cảnh kết giật tập sau.
8. **Âm thanh:** tiếng đòn đồng bộ từng cú, gió, nhạc nền theo cảnh.
Nâng cấp thêm cho cảnh đánh (khi có thể): quay chậm đòn quyết định + zoom cận mặt, chiêu cuối có cảnh riêng, nhân vật phụ (Bát Giới, Sa Tăng) có chiêu riêng, tiếng đòn đồng bộ.

## Họp hằng ngày, nghiên cứu thị trường, đổi hướng (người dùng yêu cầu, 2026-12-29)
Ngoài họp sáng, **cần là họp** (2026-12-29): `core/meetings.py` họp đột xuất khi có sự cố, việc hỏng, quá hạn, thí nghiệm có kết luận, Short bật lên hoặc tụt (trần `meeting.*` trong cấu hình).
**Đã họp thì phải làm** (người dùng yêu cầu, 2026-12-29): mỗi quyết định có người làm, chỉ ghi xong khi có bằng chứng, họp sau báo lại (`core/followup.py`).
Hệ thống phải tự động 100% và ngày càng tốt hơn: không chờ người dùng gửi kênh hay ý tưởng; thiếu gì thì bổ sung, thêm nhân viên/phòng bao nhiêu cũng được nếu làm việc thật. Hướng đang làm không phát triển được thì được phép dừng và chuyển.
`tools/meeting.py` chạy mỗi ngày: số liệu, kênh tham khảo (tự tìm thêm; `series/nghien_cuu/`), ảnh bìa (mỗi tuần), xu hướng web, bài học cho biên kịch (`docs/TREND_NOTES.md`), tiêu đề tập chưa lên lịch (`publish/titles.json`), xét hướng đi mỗi tuần (chỉ chuyển khi đủ >=21 ngày số liệu và 2 lần liền kết luận chuyển). Việc cần sửa mã nằm ở `publish/meetings/backlog.md`: đọc và làm khi vào phiên. Học khuôn của kênh khác, không chép nhân vật/cốt truyện/ảnh.
