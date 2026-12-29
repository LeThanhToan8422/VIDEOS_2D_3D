# VIDEOS_2D_3D

Kho sản xuất video hoạt hình tự động bằng mã. Hệ thống dùng chung cho mọi series; mỗi series là một thư mục riêng, thêm hay xoá series không đụng mã dùng chung.

```
VIDEOS_2D_3D/
├─ core/      # MIN CHILL: database, hàng đợi, điều phối, kiểm tra, đăng bài, Sếp
├─ studio/    # văn phòng 3D, đăng bài, số liệu, chạy hàng render
├─ engine/    # đường dẫn và xử lý giọng đọc dùng chung
├─ series/    # kenh.json, lich_dang.json và đúng hai series
├─ tests/
└─ docs/
```

## Series
- `series/2D_3D/`: nhân vật 2D trên nền 3D (Blender). Luật quay: `series/2D_3D/docs/QUAY_PHIM.md`.
- `series/3D_3D/`: nhân vật 3D trên nền 3D (chưa có tập).

Video của series nằm ở `series/<mã>/output/epNN_FULL.mp4`.

## Chạy
- Văn phòng (chỉ xem, có khung nhắn Sếp): `start.bat`, rồi mở http://127.0.0.1:8791.
- Đăng bài: `python studio/publish.py plan | push | run`. Chỉ series có `"publish": "tu_dong"` mới được đăng.
- Test: `python -X utf8 -m unittest discover -s tests -t .`
- File tạm nặng ghi ra `%USERPROFILE%\tdk_work` (đổi bằng biến `STUDIO_WORK`).

## Một series gồm
`series/<mã>/series.json` (tên, biểu tượng, `publish`, mẫu mô tả bài đăng). Muốn vào hàng render chung thì khai `"render": "<script>"`; script nhận mã tập và ghi `output/<tập>_FULL.mp4`.
