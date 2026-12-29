# MIN CHILL 2.0 – Bảo mật

- Khoá ở `secrets/` (không vào git) và GitHub Secrets. Không in, không đưa vào prompt. Nhật ký gửi cho Claude được che chuỗi giống khoá.
- Repo công khai: không commit dữ liệu cá nhân. `core/privacy.py` chặn đăng nếu kịch bản hoặc tiêu đề có email, số điện thoại, khoá; `release` từ chối file có chuỗi giống khoá.
- Quyền kiểm ở backend (`agents.require`): duyệt tập, đánh dấu bài học, chạy lại việc hỏng. Cấu hình nhạy cảm chỉ `owner`. Audit log chỉ thêm.
- Dữ liệu từ ngoài (bình luận, web) là dữ liệu không tin cậy. Bình luận được phân loại theo luật, không đưa vào prompt. Kết quả tìm web có đi vào cuộc họp của hệ thống cũ; công cụ của Claude ở đó bị giới hạn.
- Engineer không chạy lệnh, không đụng vùng cấm (`repair.PROTECTED`), không tự merge khi chưa qua `release`.

## Khi nghi lộ khoá
1. Thu hồi tại nơi cấp (Google Cloud, Buffer, GitHub). 2. Đăng nhập lại (`publish.py auth` cho YouTube). 3. Cập nhật GitHub Secret. 4. `credentials` để kiểm.

## Giới hạn đã biết
Khoá lưu dạng file thường trên máy. Kiểm riêng tư chỉ theo mẫu. Kiểm bản quyền tài sản chưa tự động.
