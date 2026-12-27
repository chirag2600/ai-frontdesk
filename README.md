# AI Front Desk

A production-quality RAG-powered chat widget for local service businesses. Answer customer questions from your business content, capture leads, and send them to Google Sheets or n8n webhooks—all from one configurable codebase.

**Live demo**: [placeholder](https://sparklenest-demo.vercel.app)

[GIF showing widget in action — placeholder]

## Why This?

- **Multi-tenant**: One codebase, many clients. Add a new client by copying a folder and editing a YAML file.
- **RAG-powered**: Answers only what's in your content. No hallucinations about pricing or policies.
- **Lead capture**: Detects buying intent, collects details naturally in conversation (not a form).
- **Automation-ready**: Sends leads to Google Sheets and n8n webhooks within seconds.
- **Portable widget**: Installs with a single script tag. Works on any website, WordPress, Wix, React.

## Tech Stack

- **Backend**: Python 3.12, FastAPI, LangGraph (agentic RAG)
- **LLM**: Provider-agnostic (default: **Google Gemini FREE**, also supports OpenAI)
- **Vector DB**: Postgres + pgvector (Supabase free tier in prod, Docker locally)
- **Widget**: React 18, TypeScript, Vite (~150 KB gzipped, Shadow DOM isolated)
- **Demo Site**: Next.js App Router + Tailwind
- **Automation**: n8n workflow (export included)
- **DevOps**: Docker Compose locally, GitHub Actions CI

## Setup (10 Commands)

### Local Development

```bash
# 1. Clone repo
git clone <repo> ai-front-desk
cd ai-front-desk

# 2. Copy env
cp .env.example .env
# Edit .env with your Google Gemini key (FREE!)
# Get key: https://ai.google.dev → Get API Key

# 3. Start Postgres + pgvector
docker compose up -d

# 4. Install backend deps
cd backend
python -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ..

# 5. Ingest demo content
python -m app.ingest --client sparklenest --source ./clients/sparklenest/content

# 6. Start backend
cd backend
uvicorn app.main:app --reload
# Backend runs at http://localhost:8000

# 7. Install widget + web
cd ../widget && npm install && npm run build
cd ../web && npm install

# 8. Start Next.js demo site
npm run dev
# Demo site at http://localhost:3000, widget embedded on home page

# 9. Run tests
cd ../backend && pytest

# 10. Run evals
cd ../evals && python run_evals.py
```

## Architecture

```
┌─────────────────┐
│   Host Website  │
│   <script>      │
│   data-client   │◄─────────────────┐
│   </script>     │                  │
└────────┬────────┘                  │
         │                           │
         │ HTTPS                     │
         │ /chat (SSE)              │
         │ /widget-config           │
         │ /health                  │
         │                           │
    ┌────▼──────────────────────────┐
    │ FastAPI Backend               │
    │ ┌─────────────────────────┐  │
    │ │ LangGraph Agent         │  │
    │ │ Tools:                  │  │
    │ │  • search_knowledge     │  │
    │ │  • save_lead            │  │◄──┐
    │ │  • get_booking_link     │  │   │
    │ │  • check_hours          │  │   │
    │ └─────────────────────────┘  │   │
    │             ▲                 │   │
    │             │                 │   │
    │         (tool calls)          │   │
    │             │                 │   │
    │  ┌──────────▼──────────┐      │   │
    │  │ Vector Store        │      │   │
    │  │ (top-5 chunks)      │      │   │
    │  └─────────────────────┘      │   │
    └────┬──────────────────────────┘   │
         │                               │
    ┌────▼─────────────────────────┐   │
    │ Postgres + pgvector          │   │
    │ ┌─────────┐ ┌──────────────┐ │   │
    │ │ chunks  │ │ conversations│ │   │
    │ │ leads   │ │ usage_logs   │ │   │
    │ └─────────┘ └──────────────┘ │   │
    └───────────────────────────────┘   │
                                         │
              (async)                    │
         Google Sheets ◄──────n8n webhook │
         Email ◄──────────────────────────┘
         HubSpot (optional)
```

**Data flow**:
1. Widget sends user message to `/chat` (client_id, session_id, message)
2. Backend retrieves top-5 relevant chunks (filtered by client_id)
3. Agent calls LangGraph with system prompt, context, and tools
4. If user mentions booking/pricing/availability, agent triggers lead capture
5. User provides details (name, contact, area, time)
6. Agent validates and calls `save_lead()`
7. Lead saved to Postgres, appended to Google Sheets, POSTed to n8n
8. n8n sends email to business owner + optional HubSpot contact creation

## Configuration

Each client lives in `clients/{client_id}/` with a `config.yaml`:

```yaml
business_name: SparkleNest Cleaning
greeting: "Hi! 👋 I'm SparkleNest's assistant. How can I help?"
tone: friendly, professional
brand_colors:
  primary: "#2563eb"
  text: "#1f2937"
  background: "#ffffff"
logo_url: https://example.com/logo.png
business_hours:
  timezone: "America/Chicago"
  monday: "09:00-18:00"
  tuesday: "09:00-18:00"
  # ... etc
booking_url: https://cal.com/sparklenest
lead_fields:
  required: [name, contact, service, area]
  optional: [preferred_time, notes]
webhook_url: https://your-n8n.com/webhook/leads
google_sheet_id: 1ABC...xyz
allowed_origins:
  - https://example.com
  - https://www.example.com
max_messages_per_session: 50
```

**Add a new client**:
1. `mkdir -p clients/newclient/content`
2. Create `clients/newclient/config.yaml` (copy sparklenest's and edit)
3. Add `.md` files to `clients/newclient/content/`
4. Run: `python -m app.ingest --client newclient --source ./clients/newclient/content`
5. Widget auto-detects via `data-client="newclient"`

## Demo Client

**SparkleNest Cleaning** (Austin, Texas):
- Services: standard clean, deep clean, move-in/out, office
- Pricing: $150–$250 for homes, $0.15/sq ft for offices
- Service areas: Austin, TX 78701–78741
- Booking: Cal.com link (placeholder)
- 20+ FAQ, booking policy, guarantee, guarantee

Browse the content in `clients/sparklenest/content/`.

## Evals (Accuracy)

The repo includes 25 Q&A test cases + 5 injection attempts + 3 lead capture flows:

```bash
cd evals
python run_evals.py
```

**Latest scores**:
| Metric | Score |
|--------|-------|
| Answer accuracy (25 Q&A) | TBD |
| Citation rate | TBD |
| Injection refusal rate | TBD |
| Lead capture success | TBD |

Target: 90%+ on all metrics.

## Deploy

**Backend**: Render.com or Railway  
**Database**: Supabase (Postgres + pgvector)  
**Widget + Web**: Vercel  

See [deploy.md](docs/deploy.md) for detailed steps.

**Cost estimate** (1,000 chats/month):
- LLM calls: **$0** (Google Gemini FREE tier, 60 req/min)
- Database: Free tier (Supabase)
- Backend: ~$5–$10 (Render hobby plan + overages)
- Widget + Web: Free tier (Vercel)
- **Total: ~$5–$10/month** (or $0 fully local with Ollama)
- Upgrade to OpenAI later: +$5–$10/month for unlimited speed

## Docs

- [Architecture](docs/architecture.md): System design, data model, security
- [Deploy](docs/deploy.md): Production setup
- [New Client](docs/new-client.md): Onboard a client in <30 minutes
- [Development](docs/development.md): Local setup, debugging, contributing

## For Recruiters / Sales

This repo demonstrates:
- **Full-stack AI engineering**: LLM integration, RAG, multi-tenancy, real-time streaming
- **Production practices**: Testing, rate limiting, error handling, monitoring, CI/CD
- **Thoughtful design**: Lead capture UX, injection safety, cost optimization, isolation
- **Business value**: Portable, deployable product with clear ROI

See [/how-it-works](https://sparklenest-demo.vercel.app/how-it-works) for a detailed walkthrough.

## Contributing

1. Create a branch: `git checkout -b feat/something`
2. Make changes, test locally: `docker compose up && pytest && npm run test`
3. Push and open a PR
4. CI runs lint, test, build, and evals
5. Merge once green

## License

MIT (or your choice)

---

**Questions?** Open an issue or check [docs/development.md](docs/development.md).
