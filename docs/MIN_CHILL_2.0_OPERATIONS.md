# MIN CHILL 2.0 – Vận hành

Chạy mọi lệnh từ thư mục repo, dạng `python -X utf8 -m core.cli <lệnh>`.

## Bật / tắt
| Việc | Lệnh |
|---|---|
| Tự khởi động cùng Windows | `autostart on` / `off` / `autostart` (xem) |
| Vòng điều phối | `run` (một tập: `run --only tay_du_ky:ep10`) |
| Vòng render | `python -X utf8 series/tay_du_ky/tools/render_queue.py` (dừng: tạo file `tdk_work/queue.stop`) |
| Văn phòng chỉ xem | `python -X utf8 series/tay_du_ky/tools/office_view.py` |

Không chạy `control.py` song song: đó là hệ thống cũ, có luồng tự đăng và tự viết riêng.

## Xem tình hình
`status`, `health`, `actions` (việc đang mở), `cost`, `plan` (điều phối sẽ làm gì), `meeting`, `weekly`, `lessons`, `notes`.

## Việc tự chạy khi `run` mở
Mỗi ngày sau giờ họp: nghiên cứu (`research.py`), viết thêm kịch bản khi kho dưới 14 tập (`write_next.py`, model Opus, khoảng 8–30 lượt một tập), tự sửa một việc hỏng nếu `repair.enabled`.
`licenses` kiểm nguồn file media; `bench engineer|script|research` chấm Agent (tốn lượt Claude).

## Quyền chỉ chủ sở hữu đổi
Ngân sách (`budget.*`), ngưỡng duyệt (`quality.*`), `repair.enabled`, `ceo.use_claude`, `backup.master_dir`.

## Áp bản sửa mã và quay lui
`repair <mã> --note "lỗi"` tạo nhánh chờ. `release <nhánh>` thử ở staging rồi mới gộp, in mốc quay lui. `rollback <mốc>` tạo commit revert.
