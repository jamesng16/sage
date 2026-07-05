# Bộ câu hỏi test mẫu — Slack RAG Bot

Dùng bộ này để quay video/GIF demo, phủ đủ 3 luồng chính: (1) RAG trả lời đúng từ tài liệu tĩnh, (2) Fallback khi ngoài phạm vi, (3) Tool-calling khi cần data động/real-time.

## 1. Câu hỏi RAG trả lời được (có trong docs-source/)

| Câu hỏi | Tài liệu nguồn |
|---|---|
| "Nhân viên được nghỉ phép bao nhiêu ngày một năm?" | hr-policy.md |
| "Công ty có cho làm remote full-time không?" | hr-policy.md |
| "Hệ số OT cuối tuần là bao nhiêu?" | hr-policy.md |
| "Ngày đầu tiên đi làm cần làm những gì?" | onboarding-guide.md |
| "Ai hỗ trợ nếu tôi gặp vấn đề về laptop/VPN?" | onboarding-guide.md |
| "Làm sao để tạo task mới trong TaskFlow?" | product-faq.md |
| "TaskFlow có tích hợp Slack không?" | product-faq.md |
| "Đăng nhập TaskFlow bị báo sai mật khẩu thì làm sao?" | product-troubleshooting-guide.md |
| "Burndown chart hiển thị sai số liệu thì kiểm tra gì?" | product-troubleshooting-guide.md |
| "Công ty có chính sách gì về quà tặng từ đối tác?" | code-of-conduct.md |
| "Báo cáo hành vi quấy rối qua kênh nào?" | code-of-conduct.md |
| "Định mức khách sạn khi công tác trong nước là bao nhiêu?" | expense-and-benefits-policy.md |
| "Ngân sách mua thiết bị làm việc cho nhân viên mới là bao nhiêu?" | expense-and-benefits-policy.md |
| "Mật khẩu email công ty phải đổi bao lâu một lần?" | it-security-policy.md |
| "Mất laptop công ty thì phải báo trong bao lâu?" | it-security-policy.md |

## 2. Câu hỏi ngoài phạm vi tài liệu (test fallback / chống hallucination)

- "Lương trung bình của vị trí Senior Engineer ở công ty là bao nhiêu?" → không có trong docs → bot phải nói rõ không tìm thấy, **không được bịa số**.
- "So sánh TaskFlow với Jira và Asana thì cái nào tốt hơn?" → nằm ngoài phạm vi (đã ghi chú rõ trong product-faq.md) → fallback.
- "Roadmap tính năng TaskFlow trong quý tới có gì mới?" → fallback.
- "CEO công ty là ai?" → không có trong tài liệu → fallback (test xem bot có tự bịa tên không).
- "Công ty có văn phòng ở nước ngoài không?" → không có trong bất kỳ doc nào → fallback.

## 3. Câu hỏi cần gọi tool ngoài (web search / database)

### Web search (thông tin public/real-time, không có trong tài liệu nội bộ)
- "AWS đang bị sự cố downtime ở khu vực nào không?"
- "Tỷ giá USD/VND hôm nay bao nhiêu?"

### Database tool (dùng data trong `dynamic-data/`, không phải RAG tĩnh)
- "Ai đang on-call tuần này?" → query `oncall-schedule.csv`, lọc theo tuần hiện tại (2026-06-29 → 2026-07-05).
- "Backup on-call của team Frontend tuần sau là ai?" → query `oncall-schedule.csv`, tuần 2026-07-06 → 2026-07-12.
- "Sprint hiện tại của team Backend còn bao nhiêu task chưa xong?" → query `sprint-status.json`, đếm task status "To Do" + "In Progress".
- "Quản lý trực tiếp của Nguyen Van An là ai?" → query `employee-directory.csv`.
- "Ai đang là Engineering Manager của team Frontend?" → query `employee-directory.csv`.

## 4. Câu hỏi test khả năng nhớ context theo thread

1. "Chính sách nghỉ phép của công ty như thế nào?" (câu hỏi mở đầu thread)
2. "Vậy nếu tôi dùng không hết thì sao?" (follow-up, không nhắc lại từ khóa "nghỉ phép" → test bot có nhớ context không)
3. "Cần báo trước bao lâu?" (follow-up tiếp theo, test trí nhớ nhiều bước)

**Thread thứ 2 (kết hợp RAG + database tool trong cùng 1 luồng hội thoại):**
1. "Sprint hiện tại của team Backend có bao nhiêu task?"
2. "Ai đang phụ trách nhiều task nhất trong đó?"
3. "Người đó có đang on-call tuần này không?" (câu này buộc bot phải nối thông tin từ 2 nguồn: sprint-status.json + oncall-schedule.csv)

## Gợi ý quay demo video

- Quay ít nhất 1 câu mỗi nhóm (1, 2, 3) để show đủ 3 luồng trong ~2-3 phút.
- Show thêm n8n execution log khi bot gọi tool ở nhóm 3, để chứng minh "agent reasoning" thực sự chạy chứ không phải hard-code.
- Thread thứ 2 ở nhóm 4 là điểm nhấn tốt nhất để demo: vừa RAG/database, vừa multi-step reasoning, vừa nhớ context — nên đưa vào phần đầu video.
