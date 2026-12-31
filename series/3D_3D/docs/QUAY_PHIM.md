# 3D_3D – luật quay dựng

Chủ kênh chốt 2026-12-30: **video dài, khung ngang 1920x1080** (không phải Short). Cách kể, máy quay, bối cảnh, chấm mù làm
theo 2D_3D (`series/2D_3D/docs/QUAY_PHIM.md`), chỉ khác nhân vật là 3D và khung ngang.
Gốc đối chiếu: @TOI-Histoire, học thêm cách quay và dựng hình của @RicksClips3000 (`docs/nghien_cuu/`).

- Nhân vật: `toon.py` (đầu to không mũi, mí nặng, hai mảng sáng tối, viền chàm; theo lối của kênh đối chiếu, nhân vật riêng).
- `ep01/` là tập đang chuẩn bị: lời bản dài ở `lines.py` (tập nói dối). `film.py` mới có cảnh cho lời ngắn cũ, còn phải dựng thêm cảnh.

## Luật từ soát tập
Đọc `docs/LUAT_SOAT_TAP.md` trước khi dựng mỗi tập.

## Xưởng chung (từ tập 2)
- `xuong.py`: bối cảnh, diễn viên, ánh sáng, máy quay. Tập chỉ viết `epNN/canh.py` (cảnh, `ANGLE`, `KIEU`); **không chép `film.py`**.
  `blender -b -P xuong.py -- <timeline.json> <thư mục ra> <tỉ lệ %> <epNN/canh.py> [khung,...]`
- Máy: mỗi cảnh tự nhận một kiểu luân phiên (`MAY`, `VONG`); muốn chỉ định thì ghi `KIEU['mã cảnh'] = 'thap'`.
- Nét mặt: `flat happy shock angry worry smug laugh cry sad sweat`. Đám đông: `dam_dong(x, y, rong, hang)`.
- `hieu_ung.py`: `chuyen` (lia, phong, tron), `vet_toc`, `va_cham` (đặt phía trên đầu, không đè mặt), `vi_tri_so` (chỗ bật số).
- Đường vẽ theo toạ độ tuyệt đối (dây) cho vào `HIDE`, không cho vào `LOOSE`.
- `ep01/film.py` giữ nguyên làm bản gốc của tập đã dựng.
