# Bộ nhớ bài học (đặc tả §20)

Lỗi mà các bước kiểm bắt được được lưu lại để tập sau không lặp lại.

## Luồng
1. Nguồn: `qa_reports` (kiểm kỹ thuật, khung mẫu, duyệt nội dung), lấy báo cáo mới nhất của mỗi (tập, người kiểm).
2. `core/knowledge.py` xếp mỗi lỗi vào một nhóm (Claude ghi trường `nhom`; báo cáo cũ xếp theo từ khoá), lưu vào `knowledge_entries` + `knowledge_evidence` (migration 002). Nạp lại không nhân đôi.
3. Một tập = "quan sát"; từ 2 tập = "lặp lại".
4. Bài học thuộc khâu viết (đã gặp ở >= 2 tập hoặc >= 3 lần) lấy bằng `knowledge.advice()` để đưa vào đề bài viết kịch bản (hiện chưa có công cụ tự viết).
5. Bài học thuộc engine là danh sách việc sửa mã; không gửi cho biên kịch vì biên kịch không sửa được.
6. Sửa xong thì đánh dấu; gặp lại sau đó thì tự mở lại (version tăng, có audit).

## Lệnh
    python -m core.cli lessons
    python -m core.cli lesson-fixed <series>:lo_lung --note "đặt nhân vật xuống đất"

`orchestrator.tick` tự nạp mỗi nhịp.

## Chưa có
- Bài học từ số liệu người xem (giai đoạn 4).
- Tự mở việc sửa engine và hiện lên văn phòng.
- Mỗi lỗi chỉ vào một nhóm, kể cả khi một câu nêu hai lỗi.
- Chưa đo được bài học có làm giảm lỗi thật không; cần vài tập đi qua dây chuyền.
