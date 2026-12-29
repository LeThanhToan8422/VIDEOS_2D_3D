# VIDEOS_2D_3D

Kho sản xuất video hoạt hình tự động bằng mã. Hệ thống dùng chung cho mọi series; mỗi series là một thư mục riêng, thêm hay xoá series không đụng mã dùng chung.

```
VIDEOS_2D_3D/
├─ core/      # MIN CHILL: database, hàng đợi, điều phối, kiểm tra, đăng bài, Sếp
├─ studio/    # văn phòng 3D, đăng bài, số liệu, chạy hàng render
├─ engine/    # đường dẫn và xử lý giọng đọc dùng chung
├─ series/    # kenh.json, lich_dang.json, nghien_cuu/ và một thư mục cho mỗi series
├─ tests/
└─ docs/
```

## Series
- `series/tai_sao/`: "Tại Sao Thế?", nhân vật 2D trên nền 3D (Blender). Luật quay: `series/tai_sao/docs/QUAY_PHIM.md`.
- Series nhân vật 3D trên nền 3D: chưa làm.

## Chạy
- Văn phòng (chỉ xem, có khung nhắn Sếp): `start.bat`, rồi mở http://127.0.0.1:8791.
- Đăng bài: `python studio/publish.py plan | push | run`. Chỉ series có `"publish": "tu_dong"` mới được đăng.
- Test: `python -X utf8 -m unittest discover -s tests -t .`
- File tạm nặng ghi ra `%USERPROFILE%\tdk_work` (đổi bằng biến `TDK_WORK`).

## Một series gồm
`series/<mã>/series.json` (tên, biểu tượng, `publish`, mẫu mô tả bài đăng). Muốn vào hàng render chung thì khai `"render": "<script>"`; script nhận mã tập và ghi `output/<tập>_FULL.mp4`.
