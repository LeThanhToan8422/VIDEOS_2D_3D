# WHAT IF – QUY TẮC THIẾT KẾ NHÂN VẬT (HYBRID PNG + RIG PYCAIRO)

Áp dụng cho **tất cả nhân vật chính và nhân vật phụ** của series `series/what_if/` (2D chibi, 1920x1080, 24fps).
Cổng duyệt vẫn giữ chuẩn của repo: **mọi hạng mục phải >= 9/10** và phải xem ảnh thật ở 3 mức (toàn khung, crop 100%, ghép phòng) trước khi chốt.

---

## 1. KIẾN TRÚC BẮT BUỘC: HYBRID PNG SPRITE + RIG PYCAIRO (CÁCH 1)

KHÔNG vẽ tóc (và các phần trang phục phức tạp về sau) bằng 1 khối vector phẳng gây cảm giác cứng/nhựa. Mọi nhân vật mới (cả nhân vật chính lẫn nhân vật phụ) phải dùng kiến trúc **Hybrid PNG + Rig Pycairo**:

### 1.1 Phân tách lớp (Layering)
1. **Lớp PNG nền trong suốt (vẽ tay/sinh ảnh nét anime chi tiết):**
   - Thư mục lưu chuẩn: `series/what_if/assets/hair/` (hoặc `assets/parts/` nếu tách thêm thân/trang phục).
   - Quy ước đặt tên: `<tên_nhân_vật>_back.png` (tóc sau) và `<tên_nhân_vật>_front.png` (tóc trước + phụ kiện tóc: nơ, kẹp, tai nghe...).
   - Nạp qua hàm cache `_hair_png(cr, name, cx, cy, w_px, h_px)` trong `series/what_if/characters.py` (dùng `cairo.FILTER_BEST`, luôn có nhánh fallback vector nếu thiếu file PNG).
   - **Lớp thân & trang phục (Full Hybrid mở rộng):** có thể bổ sung `<tên>_torso.png` gắn giữa tay sau/chân và đầu để đạt độ chi tiết ~95–98% giống ảnh thiết kế gốc.
2. **Lớp Animate sống bằng Pycairo:**
   - **Khuôn mặt:** mắt, đồng tử liếc (`look`), chớp mắt, lông mày, má hồng, mũi, miệng & **đủ 5 khẩu hình nhép thoại (`vM`, `vA`, `vO`, `vE`, `vU`) + 8 biểu cảm chuẩn**.
   - **Tay & Chân:** vẽ động bằng rig `rig.py` (`_fem_legs`, `_fem_arms`, `draw_legs`, `arms2`) để các tư thế `walk_a`, `run_a`, `sit`, `point`, `cross`, `headhold`, `cheer_w`, `shrug` chạy mượt 24fps.
   - **Thứ tự vẽ bắt buộc:**
     `hb()` → `back_hair.png` → `he()` → chân → tay (nếu layer='back') → thân/trang phục → tay (nếu layer='front') → `hb()` → tai & khuyên tai → đầu & mặt (mắt/mày/miệng động) → `front_hair.png` → `he()` → tay (nếu layer='late').

### 1.2 Quy chuẩn tạo & tách nền sprite PNG
- Sinh/vẽ sprite **chính diện (front-facing)**, căn giữa khung vuông (1024×1024), trên nền **trắng tinh `#FFFFFF`**, KHÔNG bóng đổ nền, KHÔNG chữ, KHÔNG sticker lấp lánh, KHÔNG vẽ sẵn mắt/mũi/miệng/cổ/thân trong lớp tóc.
- Lớp `front` phải để **vùng khuôn mặt ở giữa trống hoàn toàn (`#FFFFFF`)** để lộ mặt Pycairo bên dưới.
- Tách nền sang RGBA PNG bằng **BFS flood-fill từ 4 viền ảnh** (ngưỡng trắng ~236) + **làm mềm viền 1px (anti-aliased fringe)** để không có viền trắng khi ghép lên nền tối/màu, đồng thời **không ăn nhầm các chi tiết trắng khép kín** như chuỗi ngọc trai, kẹp thỏ trắng.

---

## 2. QUY TẮC THẨM MỸ & CĂN KHỚP (ĐÃ DUYỆT)

1. **KHÔNG để tóc che mắt:**
   - Mắt và toàn bộ đồng tử phải thoáng rõ ở biểu cảm thường lẫn các biểu cảm khác.
   - Hạ nhẹ cụm mắt/mũi/miệng (`y_off ≈ +0.07R .. +0.09R` cho nữ, `+0.15R` cho mắt nam) và căn `front_hair.png` cao vừa đủ để mái nằm trên mắt, nhưng **lọn tóc mai hai bên vẫn ôm gọn má** (không để lộ viền mặt tròn quá rộng).
2. **Silhouette tóc riêng biệt cho từng nhân vật:**
   - Mỗi nhân vật phải có kiểu tóc, màu tóc và phụ kiện nhận dạng riêng (khuyên tai, nơ, kẹp, kính, tai nghe...) — không dùng lại cùng 1 dáng tóc cho nhiều nhân vật.
3. **Tỉ lệ thân hình (Chibi quyến rũ & hiện đại):**
   - **Nhân vật nữ:** dáng đồng hồ cát chibi mềm mại (`_fem_body_path`, `_fem_skin_torso`, `_bust_shading`, `_fem_legs` đùi thon dần xuống cổ chân), mắt hạnh nhân chuyển sắc 4 tầng có đuôi mi cong.
   - **Nhân vật nam (mẫu chuẩn: PETER):** khuôn mặt thon gọn (`rx=0.92, ry=0.88`), mắt sắc tự tin nửa mí (`_peter_eye`), tóc layer bồng bềnh có độ nhọn nhẹ, trang phục streetwear rõ lớp.
4. **Tính tương thích rig:**
   - Mọi nhân vật phải giữ đúng chữ ký hàm `fn(cr, cx, fy, R, e, body='down') -> cy` để tương thích trực tiếp với `sheet.py`, `director.py`, `play.py`, `acting.py` và `fightfx.py`.

---

## 3. QUY TRÌNH THÊM NHÂN VẬT MỚI (CHÍNH HOẶC PHỤ)
1. Chốt concept/ảnh mẫu (màu tóc, kiểu tóc riêng, phụ kiện, trang phục).
2. Tạo cặp sprite `*_front.png` và `*_back.png` (tách nền RGBA sạch vào `series/what_if/assets/hair/`).
3. Viết hàm nhân vật trong `series/what_if/characters.py` dùng `_hair_png()` + rig mặt/tay/chân Pycairo, thêm vào `CAST`.
4. Chạy `python series/what_if/tools/sheet.py` → soi trực tiếp `cast.png`, `expressions.png`, `poses.png`, `room1/2.png` → kiểm tra kỹ **mắt không bị tóc che**, **tóc ôm gọn má**, **tay giơ không bị đè lỗi**, **biểu cảm & viseme rõ**.
5. Ghi điểm vào `series/what_if/docs/REVIEW_LOG.md` (>= 9/10 mới chốt) rồi commit cả code lẫn `assets/hair/*.png`.
