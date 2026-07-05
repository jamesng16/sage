# Hướng dẫn Xử lý Sự cố — TaskFlow

## 1. Không đăng nhập được

**Triệu chứng:** Nhập đúng email/mật khẩu nhưng báo lỗi "Invalid credentials".

**Cách xử lý:**
1. Kiểm tra Caps Lock, đảm bảo gõ đúng domain email công ty (`@techviet.com`).
2. Thử "Forgot Password" để reset.
3. Nếu tài khoản bị khóa sau 5 lần nhập sai, chờ 15 phút hoặc liên hệ `#it-support` để mở khóa thủ công.
4. Kiểm tra kết nối VPN nếu đang truy cập từ ngoài văn phòng — TaskFlow yêu cầu VPN cho môi trường Admin.

## 2. Task không đồng bộ / hiển thị sai trạng thái

**Triệu chứng:** Task đã cập nhật trên Desktop App nhưng không hiện trên bản Web, hoặc ngược lại.

**Cách xử lý:**
1. Kiểm tra kết nối mạng, thử refresh (Ctrl/Cmd + R).
2. Đăng xuất và đăng nhập lại để force sync.
3. Kiểm tra phiên bản Desktop App — nếu cũ hơn 2 tuần so với bản mới nhất, cập nhật qua Settings → Check for Updates.
4. Nếu vẫn lỗi, gửi log đồng bộ (Settings → Export Sync Log) cho `#it-support` kèm task ID bị lỗi.

## 3. Không nhận được thông báo Slack từ TaskFlow

**Triệu chứng:** Task được assign nhưng không có thông báo trong Slack.

**Cách xử lý:**
1. Kiểm tra Settings → Integrations → Slack còn ở trạng thái "Connected" không (token Slack có thể hết hạn sau 90 ngày).
2. Kiểm tra notification preferences trong TaskFlow (Settings → Notifications) — có thể đã tắt loại thông báo đó.
3. Kiểm tra xem app Slack bot "TaskFlow Bot" có bị block/mute trong workspace không.
4. Nếu vẫn lỗi, ngắt kết nối và kết nối lại tích hợp Slack.

## 4. Burndown chart hiển thị sai số liệu

**Triệu chứng:** Số liệu burndown chart không khớp với số task thực tế trên board.

**Cách xử lý:**
1. Kiểm tra timezone project settings — chart tính theo timezone project, có thể lệch với timezone cá nhân.
2. Đảm bảo các task "Done" đã được đóng đúng sprint hiện tại, không phải bị kéo nhầm từ sprint trước.
3. Chart cập nhật có độ trễ tối đa 15 phút — đợi và refresh lại nếu vừa cập nhật task.

## 5. Lỗi API / Rate limit khi tích hợp custom

**Triệu chứng:** Gọi API TaskFlow trả về lỗi `429 Too Many Requests`.

**Cách xử lý:**
1. Giới hạn mặc định: **100 requests/phút** cho mỗi API key.
2. Áp dụng exponential backoff khi retry (đợi tối thiểu 2 giây trước khi gọi lại).
3. Nếu cần rate limit cao hơn cho use case đặc biệt, liên hệ team Platform qua `#platform-eng` để xin nâng hạn mức.

## Khi nào cần escalate lên IT thay vì tự xử lý

- Mất dữ liệu task/project không thể khôi phục.
- Nghi ngờ tài khoản bị truy cập trái phép.
- Lỗi xảy ra với nhiều người dùng cùng lúc (có thể là sự cố hệ thống, không phải lỗi cá nhân).
