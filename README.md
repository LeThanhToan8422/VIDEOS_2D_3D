# VIDEOS_2D_3D

Kho sản xuất video hoạt hình tự động bằng code (Python/pycairo/numpy + TTS + ffmpeg). Mỗi **series** là một thư mục riêng, dùng chung **engine**.

```
VIDEOS_2D_3D/
├─ engine/                    # lõi dùng lại cho mọi series (không chứa nội dung series)
│   ├─ paths.py               # đường dẫn trung tâm + thiết lập sys.path (đổi series bằng env TDK_SERIES)
│   ├─ chibi.py  rig.py       # primitive vẽ, mặt/miệng/mắt, hệ pose
│   ├─ bg.py                  # bộ dụng cụ vẽ nền, Layers (xuất lớp), grade/post
│   ├─ stage.py               # ghép lớp nền + nhân vật + ánh sáng + camera/parallax + gương
│   └─ anim.py                # khớp miệng (viseme) theo chữ Việt + chớp mắt
├─ series/
│   └─ tay_du_ky/             # series "Tây Du Ký: Đường Tăng 4.0"
│       ├─ docs/              # DESIGN_RULES.md (quy tắc), REVIEW_LOG.md (chấm điểm từng vòng)
│       ├─ characters.py      # 4 nhân vật + system orb + HUD
│       ├─ lighting.py        # preset ánh sáng từng bối cảnh
│       ├─ backgrounds/       # scenes.py (vẽ 5 bối cảnh) , legacy_props.py (đồ vật dùng chung)
│       ├─ assets/            # backgrounds/ (lớp PNG đã xuất), voices_preview/ (giọng mẫu)
│       ├─ episodes/ep01/scene01, scene02/   # mỗi cảnh: lines.py, tts.py, build.py, audio.py, audio/
│       ├─ tools/             # character sheet, test giọng
│       └─ output/            # video thành phẩm (mp4)
└─ archive/                   # tài liệu cũ không còn dùng (series Shorts "2D trên nền 3D")
```

## Chạy
Mọi script chạy từ bất kỳ thư mục nào: `python series/tay_du_ky/episodes/ep01/scene02/build.py 0 4100` (xem từng file).
- Khung hình tạm (hàng GB) ghi ra `WORK` = `C:\Users\as\tdk_work\<series>\` (đổi bằng env `TDK_WORK`), không nằm trong repo.
- TTS (VieNeu) chỉ chạy được trong venv: `C:\Users\as\tdk01\.venv\Scripts\python.exe` (+ `PHONEMIZER_ESPEAK_LIBRARY="C:/Program Files/eSpeak NG/libespeak-ng.dll"`, `PYTHONIOENCODING=utf8`).
- Dựng nền: `python series/tay_du_ky/backgrounds/scenes.py [tên_cảnh]` -> `assets/backgrounds/`.
- Quy trình một cảnh: `tts.py` (venv) -> `audio.py` -> `build.py` (render khung) -> ghép: `ffmpeg -framerate 24 -i <WORK>/.../frames/%05d.png -i audio/mix.wav -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -shortest output.mp4`.

## Thêm series mới
1. Tạo `series/<tên>/` với `characters.py`, `lighting.py`, `backgrounds/`, `docs/`, `episodes/`.
2. Chạy với `TDK_SERIES=<tên>`. Engine không cần sửa; nếu cần tính năng chung thì thêm vào `engine/`.
