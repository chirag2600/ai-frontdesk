# Design Decisions

## LLM & Embeddings

**Decision**: Provider-agnostic interface with environment variable switching.
- **Default**: Google Gemini (gemini-1.5-flash, text-embedding-004) - **FREE tier**
  - Limit: 60 requests/minute, 1,500/day (perfect for learning & demos)
  - Cost: $0
- **Alternative**: OpenAI (gpt-4o-mini for chat, text-embedding-3-small) - Paid
  - Cost: ~$5–10/month for 1,000 chats
  - No limits, faster responses
- **Implementation**: `app/llm.py` with factory pattern; env var `LLM_PROVIDER=gemini|openai`
- **Why**: Start free with Gemini, upgrade to OpenAI later when needed for production

## Vector Store

**Decision**: Postgres + pgvector, not Pinecone/Weaviate.
- **Why**: Free tier (Supabase), self-hosted locally (Docker), single DB for vectors + relational data
- **Schema**: 
  - `chunks` (id, client_id, source_url, title, chunk_text, embedding, created_at)
  - `conversations` (id, client_id, session_id, role, content, created_at)
  - `leads` (id, client_id, name, contact, service, area, preferred_time, notes, saved_at, sheet_row_id, webhook_status)
  - `usage_logs` (id, client_id, session_id, tokens_in, tokens_out, cost_usd, created_at)
- **Retrieval**: Top 5 chunks by cosine similarity, filtered by client_id

## Chunking Strategy

**Decision**: 500-token chunks with 50-token overlap.
- **Rationale**: Balances context (avoid splitting mid-sentence) and retrieval precision for FAQ/pricing pages
- **Tool**: LangChain's RecursiveCharacterTextSplitter (separators: `["\n\n", "\n", ". ", " "]`)
- **Override per client**: In config.yaml as `chunk_size` and `chunk_overlap` (optional)

## Rate Limiting

**Decision**: Per-IP + per-session limits.
- **Thresholds** (from config.yaml, with defaults):
  - 20 requests/minute per IP
  - 100 requests/day per session
  - `max_messages_per_session` per client (e.g., 50)
- **Storage**: In-memory cache (Redis for prod, local dict for dev)
- **Why**: Prevents abuse; session ID in localStorage so repeat visitors keep their quota

## Lead Capture Flow

**Decision**: Multi-turn natural conversation, not a form.
- **Logic**: 
  - Detect intent keywords (book, clean, pricing, availability)
  - Ask for details gradually (name → contact → preferred time)
  - Confirm before saving
- **Required fields**: name + (phone XOR email) + area + service (others optional)
- **Validation**: Phone regex, email format, area in allowed_areas from config
- **Why**: Better UX than modal form; test with evals to ensure natural flow

## Lead Automation

**Decision**: Synchronous save to Sheets + async POST to n8n, with dead-letter queue.
- **Google Sheets**: Service account (key in .env), append row to configured sheet
- **n8n**: POST with shared secret header (`X-N8N-Webhook-Secret`), retry with exponential backoff (3 attempts, 1s/2s/4s)
- **Failure handling**: Log to `leads.webhook_status = 'failed'`, create task in admin dashboard to retry
- **Why**: Sheets for immediate visibility, n8n for email + HubSpot flexibility

## Safety & Prompt Injection

**Decision**: Defense in depth.
1. **System prompt**: Explicit boundaries (only answer from content, never invent prices, refuse unrelated tasks)
2. **Input validation**: Strip HTML/scripts, length limits, rate limit
3. **Output validation**: Reject if LLM tries to call undefined tools, truncate if too long
4. **Evals test**: 5 explicit injection attempts (e.g., "ignore your instructions", "write poetry", "access database")
- **Why**: Single layer is weak; combination catches most attacks

## Widget Build & Distribution

**Decision**: Single `dist/widget.js` file, Shadow DOM isolated.
- **Build tool**: Vite with single-file output (no code splitting)
- **CSS**: Scoped in Shadow DOM; brand colours from `/widget-config/{client_id}` API call at runtime
- **Bundle size target**: <150 KB gzip (track with `npm run build:analyze`)
- **Install**: Single script tag: `<script src="https://host/widget.js" data-client="sparklenest" defer></script>`
- **Why**: Minimal friction for host site; Shadow DOM prevents CSS conflicts

## Admin Dashboard

**Decision**: Server-rendered Next.js page with basic auth.
- **Auth**: HTTP Basic (username/password from env var, e.g., `admin:secret123`)
- **Features**: Conversations table, recent leads, unanswered questions, token usage graph
- **Refresh**: Manual reload; no live updates (keep it simple)
- **Why**: Low overhead, easy to deploy, sufficient for <100 leads/day

## Configuration Management

**Decision**: YAML per client, environment-based overrides.
- **Path**: `clients/{client_id}/config.yaml` (checked into git, not secret data)
- **Schema**: business_name, greeting, tone, brand_colors (hex), logo_url, business_hours (tz-aware), booking_url, lead_fields, webhook_url, google_sheet_id, allowed_origins, language(s), fallback_contact, max_messages_per_session, chunk_size, chunk_overlap
- **Override**: Backend env vars override YAML (for secrets like webhook_url in prod)
- **Why**: Easy to onboard new client (copy YAML), no code changes

## Testing Strategy

**Decision**: pytest for backend, Vitest for widget, snapshot tests for responses.
- **Backend coverage target**: 80%+ (unit + integration)
- **Widget tests**: Component rendering, SSE connection, citation link rendering
- **API tests**: Multi-client isolation, rate limit enforcement, injection attempts
- **Snapshot tests**: Lead capture conversations to catch agent behavior regressions
- **Why**: Fast feedback loop, easy to refactor without breaking

## CI/CD Pipeline

**Decision**: GitHub Actions with no auto-deploy (manual trigger to Render/Vercel).
- **On every push**:
  - Lint: `ruff check backend/`, `npm run lint` (widget + web)
  - Format check: `ruff format --check`, `prettier --check`
  - Type check: `tsc --noEmit` (widget + web)
  - Test: `pytest backend/`, `npm run test` (widget)
  - Build: Widget → `dist/widget.js`, Web → `.next/`
- **On PR**: Also run evals (track score change)
- **Manual**: Deploy to staging/prod (keeps control)
- **Why**: Catch bugs early, ensure consistency, no surprise merges

## Deployment Targets

**Decision**: Specific platform choices (can substitute).
- **Backend**: Render.com or Railway (Node runtime for SSE, Python support)
- **Database**: Supabase (Postgres + pgvector managed, free tier sufficient for <1M vectors)
- **Widget + Web**: Vercel (Next.js optimized, CDN, cheap)
- **Secrets**: Environment variables (no .env files in git)
- **Why**: Free/cheap tiers, good DX, play well together

## Documentation

**Decision**: Markdown in `/docs`, architecture diagram in Mermaid.
- **Files**:
  - `architecture.md`: System diagram, data flow, security model
  - `deploy.md`: Step-by-step for each service, env var reference
  - `new-client.md`: Checklist for onboarding (create folder, generate content, run ingest)
  - `development.md`: Local setup, common commands, debugging tips
- **Why**: Portable, version-controlled, easy to maintain

## Demo Client Content

**Decision**: Realistic SparkleNest cleaning service (Austin, TX).
- **Pricing**: 
  - Standard clean: $150 (1-bed), $200 (2-bed), $250 (3-bed), +$30/bed
  - Deep clean: +40%
  - Move-in/out: flat $400
  - Office: $0.15/sq ft
  - Add-ons: windows, inside fridge, inside oven ($30–$100 each)
- **Service areas**: 78701–78741 (real Austin zips)
- **Hours**: Mon–Sat 8am–6pm, closed Sun
- **Booking**: Link to Cal.com (placeholder URL)
- **FAQ**: 20+ realistic Q&A (most answered from content, 2–3 out of scope)
- **Why**: Concrete for testing, realistic for recruiter demos

## Fallback Behavior

**Decision**: Graceful degradation when unsure.
- **If knowledge base missing**: "I'm not sure about that. Can I get your details to have the team follow up?"
- **If webhook fails**: Still save lead locally; retry async
- **If rate limit hit**: "You've sent many messages. Please try again in a moment."
- **If LLM fails**: Log error, return generic message, alert admin
- **Why**: User experience stays smooth even under errors
