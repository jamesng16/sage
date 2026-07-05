# CLAUDE.md

> File này cung cấp context cho Claude Code khi làm việc trong repo này.

## 1. Tổng quan dự án

**Tên:** Sage — Trợ lý AI nội bộ trên Slack (Internal Slack RAG Bot)

**Mục tiêu:** Xây dựng một bot Slack có thể trả lời câu hỏi của nhân viên bằng cách tra cứu (RAG) trên một bộ tài liệu nội bộ (HR policy, onboarding doc, product docs giả định...), nhớ context theo thread hội thoại, và có khả năng gọi thêm tool ngoài (web search, query database) khi câu hỏi vượt quá phạm vi tài liệu.

**Mục đích cá nhân:** Đây là project portfolio để demo kỹ năng AI Engineer — trọng tâm là khả năng thiết kế workflow tự động hoá (n8n), tích hợp LLM, RAG pipeline, và xây bot tương tác qua Slack API. Ưu tiên: **chạy được, dễ demo bằng video/GIF, code sạch, README rõ ràng** hơn là tối ưu hiệu năng cực hạn.

## 2. Kiến trúc hệ thống

```
Slack (Slash command / Mention / DM)
        │
        ▼
Slack App (Bolt SDK hoặc Slack Events API)
        │  (webhook)
        ▼
n8n Workflow (Webhook Trigger)
        │
        ├─► [Memory] Lấy lịch sử thread (Slack API: conversations.replies)
        │
        ├─► [Retrieval] Query Vector DB (embeddings của doc nội bộ)
        │
        ├─► [Tool Router] LLM quyết định: trả lời trực tiếp / gọi tool / cần thêm context
        │         ├─► Web Search tool (SerpAPI / Tavily)
        │         └─► Database query tool (Postgres/Airtable)
        │
        ├─► [LLM Call] Anthropic API — tổng hợp câu trả lời từ context + tool results
        │
        └─► [Response] Post lại vào Slack thread (chat.postMessage)
```

**Thành phần chính:**

| Thành phần | Công nghệ | Vai trò |
|---|---|---|
| Slack App | Slack Bolt (Node.js/Python) hoặc chỉ Slack App config | Nhận event, verify request, forward về n8n |
| Orchestration | n8n (self-hosted hoặc cloud) | Toàn bộ logic workflow, định tuyến, gọi tool |
| Vector DB | Supabase pgvector / Pinecone / Qdrant | Lưu embeddings của tài liệu nội bộ |
| LLM | Anthropic API (Claude) | Sinh câu trả lời, tool-use, ra quyết định |
| Ingestion script | Python/Node (chạy riêng, không qua n8n) | Chunk + embed tài liệu nguồn, đẩy vào Vector DB |

## 3. Cấu trúc thư mục

```
slack-ai-assistant/
├── CLAUDE.md
├── README.md
├── .env.example
├── n8n/
│   └── workflows/
│       ├── slack-rag-bot.json        # export workflow chính
│       └── ingestion-pipeline.json   # (tuỳ chọn) workflow ingest tài liệu
├── docs-source/                      # tài liệu mẫu để RAG (markdown/pdf)
│   ├── hr-policy.md
│   ├── onboarding-guide.md
│   └── product-faq.md
├── ingestion/
│   ├── chunk_and_embed.py            # script chia nhỏ + tạo embedding
│   └── requirements.txt
├── slack-app/
│   └── manifest.yml                  # Slack App manifest (scopes, events)
└── tests/
    └── sample_questions.md           # bộ câu hỏi test thủ công
```

## 4. Quy ước code & style

- **Ngôn ngữ chính cho script phụ trợ:** Python 3.11+ (ingestion) — ưu tiên type hints, docstring ngắn gọn.
- **n8n workflow:** đặt tên node rõ nghĩa bằng tiếng Anh (`Fetch Thread History`, `Query Vector DB`, `Decide Tool`...), không để tên mặc định kiểu `HTTP Request1`.
- **Biến môi trường:** không hardcode API key/token. Mọi secret qua `.env` hoặc n8n Credentials, liệt kê đầy đủ trong `.env.example`.
- **Commit message:** dạng `feat:`, `fix:`, `docs:`, `chore:` (Conventional Commits) để portfolio nhìn chuyên nghiệp trên GitHub.
- **README:** phải có kiến trúc diagram (ảnh hoặc mermaid), GIF/video demo, hướng dẫn setup từng bước — đây là phần nhà tuyển dụng xem đầu tiên.

## 5. RAG pipeline — chi tiết kỹ thuật

- **Chunking:** chia theo đoạn (~300-500 tokens), giữ overlap ~50 tokens để không mất ngữ cảnh.
- **Embedding model:** dùng `voyage-3` (Anthropic recommends Voyage AI) hoặc OpenAI `text-embedding-3-small` nếu muốn đơn giản hoá demo.
- **Similarity search:** top-k = 4-5 chunks, threshold cosine similarity ~0.75 để tránh trả lời sai khi câu hỏi ngoài phạm vi tài liệu.
- **Fallback:** nếu không tìm được chunk phù hợp → bot phải nói rõ "không tìm thấy thông tin trong tài liệu nội bộ" thay vì bịa (hallucinate). Đây là điểm quan trọng để demo cho nhà tuyển dụng thấy bạn hiểu rủi ro hallucination.

## 6. Quản lý context/memory theo thread

- Dùng `thread_ts` của Slack làm key để lưu lịch sử hội thoại.
- Lưu tạm trong n8n (Static Data / Redis node) hoặc một bảng `conversation_history` trong Postgres — **không** dựa vào việc gọi lại toàn bộ Slack API mỗi lần nếu thread dài (tốn token).
- Giới hạn số lượt nhớ lại (ví dụ 10 message gần nhất) để tránh phình context window.

## 7. Tool-calling

Khi LLM quyết định cần thêm thông tin ngoài RAG:
- **Web search tool:** dùng cho câu hỏi về thông tin public/cập nhật (ví dụ: "trạng thái của AWS hiện tại").
- **Database tool:** dùng cho câu hỏi cần data động (ví dụ: "ai đang on-call tuần này" — query từ Airtable/Postgres).
- Luôn log lại tool nào được gọi + input/output vào n8n execution log để dễ debug và để demo "agent reasoning" trong video portfolio.

## 8. Việc CHƯA cần làm trong giai đoạn đầu (out of scope)

- Không cần xử lý multi-language phức tạp (chỉ tiếng Việt + tiếng Anh cơ bản).
- Không cần auth phức tạp (SSO) — Slack OAuth cơ bản là đủ.
- Không cần scale production (rate limiting nhẹ là đủ, không cần queue system phức tạp).
- Không cần UI riêng — toàn bộ trải nghiệm qua Slack.

## 9. Khi Claude Code hỗ trợ task trong repo này

- Khi viết script ingestion hoặc test, **luôn hỏi rõ** vector DB nào đang dùng trước khi viết code kết nối, vì cấu hình client khác nhau (Pinecone vs Supabase vs Qdrant).
- Khi sửa n8n workflow JSON, giải thích bằng lời các thay đổi (vì n8n JSON khó đọc trực tiếp) trước khi ghi đè file.
- Khi viết README/docs, giữ giọng văn ngắn gọn, có phần "Why this matters" để liên kết feature kỹ thuật với giá trị thực tế (giúp portfolio thuyết phục nhà tuyển dụng).
- Ưu tiên đưa ra giải pháp đơn giản, dễ demo trước; chỉ tối ưu/phức tạp hoá khi được yêu cầu rõ.
