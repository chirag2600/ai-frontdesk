# AI Front Desk Architecture

## System Overview

```
┌─────────────────┐
│  Website        │
│  <script>       │
│  widget.js      │
└────────┬────────┘
         │ HTTPS
         │ /chat (SSE)
         │
    ┌────▼──────────────────────┐
    │  FastAPI Backend           │
    │ ┌──────────────────────┐  │
    │ │ LangGraph Agent      │  │
    │ │ Tools:               │  │
    │ │  • search_knowledge  │  │
    │ │  • save_lead         │  │
    │ │  • check_hours       │  │
    │ │  • get_booking_link  │  │
    │ └──────────────────────┘  │
    │            ▲               │
    │            │ RAG           │
    │  ┌─────────▼──────────┐   │
    │  │ Vector Store       │   │
    │  │ (top-k retrieval)  │   │
    │  └────────────────────┘   │
    └────┬──────────────────────┘
         │
    ┌────▼──────────────────┐
    │ Postgres + pgvector   │
    │ ┌──────────────────┐  │
    │ │ chunks           │  │  ← 1536-dim OpenAI embeddings
    │ │ conversations    │  │
    │ │ leads            │  │
    │ │ usage_logs       │  │
    │ └──────────────────┘  │
    └──────────────────────┘
```

## Data Flow

### Chat Request
1. Widget sends `{client_id, session_id, message}` → `/chat`
2. Backend validates input (rate limit, injection check)
3. Agent retrieves top-5 chunks (cosine similarity)
4. LLM generates response with context
5. Citations extracted from chunks
6. Response streamed via SSE
7. Saved to `conversations` table

### Lead Capture
1. Agent detects buying intent keywords
2. Guides user to provide: name, contact, service, area, time
3. Validates: phone XOR email, required fields
4. Saves to `leads` table (Postgres)
5. POSTs to n8n webhook (async, 3 retries)
6. Appends to Google Sheets
7. Failed webhooks → dead-letter queue

## Multi-Tenancy

Each client isolated by `client_id`:
- Config: `clients/{client_id}/config.yaml`
- Content: `clients/{client_id}/content/*.md`
- Data: Postgres queries filter by `client_id`
- Widget: `data-client="sparklenest"`

## LLM Switching

Environment variable `LLM_PROVIDER`:
- **openai** (default): gpt-4o-mini + text-embedding-3-small
- **gemini**: gemini-1.5-flash + text-embedding-004

Provider abstraction in `app/llm.py` and `app/embeddings.py`.

## Security

- **Rate Limiting**: 20 req/min per IP, 100 req/day per session
- **Injection Guards**: Regex patterns for "ignore instructions", "bypass", etc.
- **Admin Auth**: HTTP Basic Auth on `/admin/*` endpoints
- **CORS**: Configurable per client in `config.yaml`
- **Input Validation**: Max length, content checks

## Performance

- Widget: <150 KB gzipped
- Chat: Streaming SSE (no buffering)
- Retrieval: Cosine similarity on pgvector (fast)
- Embeddings: Batch processing during ingestion
- Webhooks: Async with backoff (doesn't block chat)

## Deployment

- **Backend**: Python 3.12 + FastAPI on Render/Railway
- **Database**: Postgres with pgvector on Supabase
- **Widget + Web**: Next.js on Vercel
- **Automation**: n8n webhook handler

## Cost Optimization

- Small LLM (gpt-4o-mini): ~$0.15/1M input tokens
- Embeddings: Batch processing during ingestion, not per-chat
- pgvector: Free tier up to 2GB on Supabase
- Render hobby plan: ~$7/month
- Total: ~$15–20/month for 1,000 chats

## Monitoring

Admin dashboard shows:
- Recent leads
- Unanswered questions
- Token usage
- Webhook failures (dead-letter queue)
