# MIN CHILL 2.0 – Kiến trúc

Một máy Windows chạy sản xuất; GitHub Actions lo đăng và canh. SQLite (`C:\Users\as\tdk_work\chill.db`, chế độ WAL) là database và hàng đợi.

```
MÁY LOCAL                                             GITHUB
core.cli run  (điều phối + việc định kỳ)              publish.yml  đăng 08:30, lấy số liệu, ghi sổ
  ├─ orchestrator: tập nào cần bước nào               watch.yml    canh sổ 13:00, ghi series/watch.json
  ├─ worker: kiểm, dựng, đóng gói                          ▲
  └─ routines: canh, đối chiếu, số liệu, sao lưu, Sếp      │ series/*/publish (sổ đăng), Release tdk-media
render_queue.py  (render, nhường máy)  ────────────────────┘
office_view.py   (văn phòng chỉ xem, 127.0.0.1:8791)
        │
     chill.db  ◄─ mọi tiến trình trên máy
```

| Lớp | Mô-đun |
|---|---|
| Trạng thái, hàng đợi, cấu hình | `db`, `state`, `queue`, `config`, `worker` |
| Sản xuất | `orchestrator`, `render`, `preview`, `pipeline`, `qa`, `privacy` |
| Đăng | `publishing/` (engine, youtube, buffer, verify) |
| Điều hành | `agents`, `ceo`, `strategy`, `decisions`, `actions`, `budget`, `breaker`, `contract` |
| Học | `analytics`, `community`, `knowledge`, `memory`, `bench`, `optimize` |
| Vận hành | `health`, `watchdog`, `watch`, `routines`, `backup`, `credentials`, `repair`, `release`, `autostart` |

Trạng thái đăng thật nằm ở sổ trong repo (GitHub ghi); database nhập lại và đối chiếu với nền tảng.
Bảng và migration: [MIN_CHILL_2.0_DATABASE.md](MIN_CHILL_2.0_DATABASE.md) (schema v6 thêm `actions`, `memory_notes`, `breakers`).
