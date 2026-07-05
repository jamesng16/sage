# Chính sách Bảo mật CNTT — TechViet Solutions

## 1. Quản lý mật khẩu & xác thực

- Bắt buộc dùng **1Password** (được cấp license công ty) để lưu trữ mật khẩu, không dùng trình duyệt lưu mật khẩu thô.
- Bật **2FA/MFA** cho tất cả tài khoản công ty: Email (Google Workspace), Slack, TaskFlow, GitHub/GitLab.
- Đổi mật khẩu tài khoản email công ty mỗi **90 ngày**. Hệ thống tự động nhắc trước 7 ngày.

## 2. Thiết bị & VPN

- Chỉ cài phần mềm công ty phê duyệt trên laptop công ty (danh sách whitelist trong Confluence nội bộ).
- Bắt buộc kết nối VPN nội bộ khi truy cập hệ thống nội bộ (TaskFlow admin, Database, Internal Wiki) từ mạng ngoài văn phòng.
- Laptop phải bật mã hóa ổ cứng (FileVault/BitLocker) và cài phần mềm quản lý thiết bị (MDM) do IT cấp.

## 3. Dữ liệu & phân loại thông tin

| Mức độ | Ví dụ | Quy định chia sẻ |
|---|---|---|
| Public | Blog, marketing material | Chia sẻ tự do |
| Internal | Tài liệu quy trình, roadmap nội bộ | Chỉ chia sẻ trong công ty, không đăng public |
| Confidential | Hợp đồng khách hàng, lương nhân viên | Chỉ người liên quan trực tiếp được truy cập |
| Restricted | Dữ liệu khách hàng cuối, secret keys | Truy cập theo least-privilege, log lại mọi truy cập |

## 4. Báo cáo sự cố bảo mật

- Nghi ngờ bị phishing/malware: báo ngay qua `#security-incident` trên Slack, **không tự ý xóa email/file nghi ngờ** trước khi IT kiểm tra.
- Mất thiết bị công ty (laptop, điện thoại): báo trong vòng **1 giờ** để IT khóa tài khoản từ xa.
- Rò rỉ dữ liệu khách hàng: kích hoạt quy trình Incident Response, thông báo cho Trưởng phòng Bảo mật trong vòng 30 phút.

## 5. API Keys & Secrets

- Không hardcode API key/secret trong code, commit vào Git. Dùng `.env` hoặc secret manager nội bộ (Vault).
- API key cho các hệ thống nội bộ (TaskFlow API, ingestion pipeline) phải rotate mỗi 6 tháng.
- Mọi request truy cập secret manager được log và review hàng tháng bởi team Security.
