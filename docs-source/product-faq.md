# Product FAQ — TaskFlow (phần mềm quản lý dự án nội bộ)

## Giới thiệu chung

**TaskFlow** là công cụ quản lý dự án nội bộ của TechViet Solutions, dùng để theo dõi task, sprint, và báo cáo tiến độ cho toàn bộ các team engineering, product, design.

## Câu hỏi thường gặp

**Q: Làm sao để tạo một task mới trong TaskFlow?**
A: Vào project tương ứng → nhấn nút "+ New Task" ở góc trên bên phải → điền tiêu đề, assignee, deadline, gắn label (bug/feature/chore) → nhấn Save. Task sẽ tự động xuất hiện trong board "To Do" của sprint hiện tại.

**Q: TaskFlow có tích hợp với Slack không?**
A: Có. Vào Settings → Integrations → Slack → kết nối workspace. Sau khi kết nối, mọi task được assign cho bạn sẽ có thông báo tự động trong kênh `#taskflow-notify` hoặc DM riêng tùy cấu hình.

**Q: Làm sao để đổi trạng thái task từ "In Progress" sang "Done"?**
A: Kéo thả thẻ task trên board Kanban, hoặc mở chi tiết task và chọn trạng thái mới trong dropdown "Status". Lưu ý: task chỉ chuyển "Done" khi đã gắn ít nhất 1 PR/commit liên kết (nếu bật chế độ strict mode).

**Q: Sprint trong TaskFlow kéo dài bao lâu?**
A: Mặc định 2 tuần/sprint, có thể tùy chỉnh trong Project Settings → Sprint Configuration. Sprint planning thường diễn ra vào sáng thứ 2 đầu sprint.

**Q: Làm sao để xuất báo cáo tiến độ (burndown chart)?**
A: Vào tab "Reports" trong project → chọn "Burndown Chart" → chọn khoảng thời gian → nhấn "Export PDF" hoặc "Export CSV".

**Q: Tôi quên mật khẩu đăng nhập TaskFlow thì làm sao?**
A: Nhấn "Forgot Password" ở trang đăng nhập, hệ thống sẽ gửi link reset qua email công ty. Nếu không nhận được email sau 5 phút, liên hệ `#it-support`.

**Q: TaskFlow có giới hạn số lượng project/task không?**
A: Không giới hạn số lượng task. Số project tối đa phụ thuộc vào gói license nội bộ hiện tại (gói Team: tối đa 20 project active cùng lúc).

**Q: Có thể phân quyền xem/sửa task theo role không?**
A: Có 3 role: Viewer (chỉ xem), Editor (tạo/sửa task), Admin (toàn quyền + quản lý thành viên). Phân quyền ở Project Settings → Members.

**Q: TaskFlow có API để tích hợp custom không?**
A: Có, REST API tại `internal-api.techviet.local/taskflow/v1`, cần API key lấy từ Settings → Developer → Generate Key. Tài liệu API chi tiết nằm ở Confluence nội bộ (ngoài phạm vi tài liệu RAG này).

## Ghi chú cho bot

Các câu hỏi về **giá cả gói license bên ngoài, so sánh với Jira/Asana, hoặc roadmap tính năng tương lai** không nằm trong phạm vi tài liệu này — bot nên trả lời "không tìm thấy thông tin trong tài liệu nội bộ" thay vì tự suy đoán.
