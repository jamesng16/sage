# Slack AI Assistant — Internal RAG Bot

Bot Slack nội bộ trả lời câu hỏi nhân viên bằng cách tra cứu tài liệu công ty (RAG), nhớ context theo thread hội thoại, và tự quyết định gọi thêm tool ngoài (web search, tra cứu data động) khi câu hỏi vượt phạm vi tài liệu.

Đây là project portfolio demo kỹ năng AI Engineer: thiết kế workflow tự động hoá bằng **n8n**, tích hợp LLM qua AI Agent, xây RAG pipeline với vector DB, và nối vào Slack qua Events API.

## Why this matters

Một bot hỏi-đáp nội bộ tưởng đơn giản, nhưng làm đúng thì phải giải quyết 3 vấn đề mà hầu hết demo AI bỏ qua:

- **Chống hallucination**: khi câu hỏi ngoài phạm vi tài liệu, bot phải nói "không tìm thấy thông tin" thay vì bịa ra câu trả lời nghe có vẻ hợp lý. Đây là rủi ro lớn nhất khi đưa LLM vào môi trường doanh nghiệp.
- **Biết khi nào KHÔNG dùng RAG**: câu hỏi cần data động (ai đang on-call, sprint còn bao nhiêu task) mà đi tra vector search thì sai hoàn toàn — bot phải tự phân loại và gọi đúng tool.
- **Nhớ context nhưng không phình token**: giữ hội thoại theo thread mà không phải gọi lại toàn bộ lịch sử Slack API mỗi lần.

## Kiến trúc

```mermaid
flowchart LR
    A[Slack: @mention trong thread] -->|Slack Trigger| B[Check Not Bot]
    B --> C[AI Agent]
    C --> D[Chat Model<br/>OpenClaude / mimo-v2.5-pro]
    C --> E[Window Buffer Memory<br/>key = thread_ts]
    C --> F[Search Internal Docs<br/>Supabase pgvector]
    F --> G[Embeddings Ollama<br/>nomic-embed-text]
    C --> H[Web Search<br/>Tavily API]
    C --> I[Lookup Employee Directory]
    C --> J[Lookup Oncall Schedule]
    C --> K[Lookup Sprint Status]
    C --> L[Slack Reply]
```

| Thành phần | Công nghệ | Vai trò |
|---|---|---|
| Slack App | Slack Events API (`app_mention`) | Nhận mention, forward về n8n qua webhook |
| Orchestration | n8n (AI Agent node) | Điều phối toàn bộ logic: quyết định dùng RAG hay tool, gọi LLM, trả lời |
| Vector DB | Supabase pgvector | Lưu embeddings tài liệu nội bộ, retrieval qua `match_documents` |
| Embedding model | Ollama `nomic-embed-text` (local, 768-dim) | Nhúng câu hỏi và tài liệu — cùng model ở cả ingest-time và query-time |
| Chat model | OpenClaude (`mimo-v2.5-pro`, OpenAI-compatible) | Sinh câu trả lời, tool-use, ra quyết định |
| Data động | n8n Data Table (employee directory, on-call, sprint status) | Trả lời câu hỏi cần thông tin thay đổi liên tục, không phù hợp để nhúng vào RAG |
| Web search | Tavily API | Thông tin công khai/real-time ngoài phạm vi tài liệu nội bộ |
| Memory | n8n Window Buffer Memory, key = `thread_ts` | Nhớ 10 lượt hội thoại gần nhất trong cùng thread |

## Cấu trúc thư mục

```
slack-ai-assistant/
├── n8n/workflows/slack-rag-bot.json   # export workflow chính (credentials đã strip)
├── docs-source/                       # tài liệu nội bộ dùng để RAG
├── dynamic-data/                      # data động cho các Lookup tool (employee, on-call, sprint)
├── ingestion/
│   ├── chunk_and_embed.py             # chia nhỏ + tạo embedding, đẩy vào Supabase
│   └── requirements.txt
├── slack-app/manifest.yml             # Slack App manifest (scopes, event subscriptions)
├── tests/sample_questions.md          # bộ câu hỏi test thủ công, dùng để quay demo
└── .env.example                       # template biến môi trường (không chứa secret thật)
```

## Setup

### 1. Tạo bảng vector trong Supabase

Vào **Supabase SQL Editor** của project, chạy:

```sql
create extension if not exists vector;

create table documents (
  id bigserial primary key,
  content text,
  metadata jsonb,
  embedding vector(768)
);

create or replace function match_documents (
  query_embedding vector(768),
  match_count int default 5,
  filter jsonb default '{}'
) returns table (
  id bigint,
  content text,
  metadata jsonb,
  similarity float
)
language plpgsql
as $$
begin
  return query
  select
    documents.id,
    documents.content,
    documents.metadata,
    1 - (documents.embedding <=> query_embedding) as similarity
  from documents
  where documents.metadata @> filter
  order by documents.embedding <=> query_embedding
  limit match_count;
end;
$$;

create index on documents using hnsw (embedding vector_cosine_ops);
```

> Dimension `768` khớp với model embedding `nomic-embed-text` của Ollama — nếu đổi embedding model, phải đổi lại dimension này ở cả bảng và ingestion script.

### 2. Ingest tài liệu vào vector DB

```bash
cd ingestion
pip install -r requirements.txt
cp ../.env.example ../.env   # điền giá trị thật vào .env, KHÔNG commit file này
python chunk_and_embed.py
```

Script này cần Ollama chạy local (`ollama pull nomic-embed-text` trước) và biến môi trường `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`.

### 3. Tạo Slack App

Vào [api.slack.com/apps](https://api.slack.com/apps) → **Create New App** → **From an app manifest** → dán nội dung `slack-app/manifest.yml`. Sau khi tạo, cài app vào workspace và lấy **Bot User OAuth Token** (`xoxb-...`) + **Signing Secret**.

### 4. Import workflow vào n8n

Import `n8n/workflows/slack-rag-bot.json` vào n8n. Sau khi import, cấu hình lại 3 credential (đã bị strip khi export):

- **Slack API** — dùng Bot Token + Signing Secret ở bước 3
- **Chat Model (OpenAI-compatible)** — API key + base URL của OpenClaude
- **Supabase API** — Project URL + service_role key
- **Ollama** — base URL local (mặc định `http://localhost:11434`)

Activate workflow, sau đó mention bot trong Slack để test.

## Demo

Dùng bộ câu hỏi mẫu trong `tests/sample_questions.md`, chia 4 nhóm để quay video/GIF:
1. Câu hỏi RAG trả lời đúng từ tài liệu
2. Câu hỏi ngoài phạm vi (test bot từ chối bịa câu trả lời)
3. Câu hỏi cần tool ngoài (web search / data động)
4. Câu hỏi follow-up trong cùng thread (test nhớ context)

## Giới hạn (out of scope)

- Không xử lý multi-language phức tạp (chỉ Việt/Anh cơ bản)
- Không có SSO, chỉ dùng Slack OAuth cơ bản
- Không có queue system, phù hợp demo/nội bộ quy mô nhỏ, chưa tối ưu cho production scale
