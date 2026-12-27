# Local Development Setup

## Prerequisites

- Python 3.12+
- Node.js 18+
- Docker & Docker Compose
- Git

## Quick Start

```bash
# 1. Clone repo
git clone <repo> ai-frontdesk
cd ai-frontdesk

# 2. Copy env
cp .env.example .env

# 3. Set your API keys in .env
# Get FREE Google Gemini key: https://ai.google.dev
# LLM_PROVIDER=gemini
# GOOGLE_API_KEY=AIzaSy...

# 4. Start services
docker compose up -d

# 5. Install dependencies
make install

# 6. Ingest demo content
make ingest

# 7. Start backend
make serve
# Backend at http://localhost:8000

# 8. In new terminal, start widget build
cd widget && npm run build

# 9. In new terminal, start web
cd web && npm run dev
# Web at http://localhost:3000
```

## Full Setup Commands

```bash
# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate
pip install -r requirements.txt

# Widget setup
cd ../widget
npm install

# Web setup
cd ../web
npm install

# Database init
docker compose up -d
# Wait for Postgres to be ready, then run init SQL
# psql postgresql://postgres:password@localhost:5432/ai_frontdesk < backend/scripts/init.sql
```

## Running Services

**Terminal 1: Postgres**
```bash
docker compose up
```

**Terminal 2: Backend**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
# http://localhost:8000
# GET http://localhost:8000/health
```

**Terminal 3: Widget**
```bash
cd widget
npm run dev  # Watch mode
# or npm run build for production build
```

**Terminal 4: Web**
```bash
cd web
npm run dev
# http://localhost:3000
```

## Testing

**Backend tests:**
```bash
cd backend
pytest -v
pytest tests/test_ingestion.py -v
pytest tests/test_safety.py -v
pytest tests/test_lead.py -v
pytest tests/test_agent.py -v
```

**Widget tests:**
```bash
cd widget
npm run test
```

**Evals:**
```bash
cd evals
python run_evals.py
# Requires backend running at http://localhost:8000
```

## Linting

**Backend:**
```bash
cd backend
ruff check .
ruff format .
```

**Widget:**
```bash
cd widget
npm run lint
```

**Web:**
```bash
cd web
npm run lint
```

## Ingestion

```bash
# Ingest SparkleNest demo
python -m app.ingest --client sparklenest --source ./clients/sparklenest/content

# Ingest another client
python -m app.ingest --client yourclient --source ./clients/yourclient/content

# Clear client chunks (re-ingest)
python -c "from app.vector_store import get_vector_store; get_vector_store().clear_client_chunks('yourclient')"
```

## Admin Dashboard

```bash
# Local admin (HTTP Basic Auth: admin/changeme)
http://localhost:8000/admin/sparklenest/dashboard

# View leads
http://localhost:8000/admin/sparklenest/leads

# View conversation
http://localhost:8000/admin/sparklenest/conversations/session-123
```

## Database Management

**Connect to Postgres:**
```bash
psql postgresql://postgres:password@localhost:5432/ai_frontdesk
```

**Common queries:**
```sql
-- See chunks
SELECT COUNT(*) FROM chunks WHERE client_id = 'sparklenest';

-- See recent leads
SELECT * FROM leads WHERE client_id = 'sparklenest' ORDER BY saved_at DESC;

-- See failed webhooks
SELECT * FROM webhook_dead_letter WHERE client_id = 'sparklenest';

-- Clear all data for client
DELETE FROM chunks WHERE client_id = 'sparklenest';
DELETE FROM conversations WHERE client_id = 'sparklenest';
DELETE FROM leads WHERE client_id = 'sparklenest';
```

## Debugging

**Backend debug logging:**
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Check widget in browser console:**
```javascript
// See if widget loaded
console.log(window.SparkleNestWidget)

// Test chat API directly
fetch('http://localhost:8000/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    client_id: 'sparklenest',
    session_id: 'test',
    message: 'What is your pricing?'
  })
}).then(r => r.text()).then(console.log)
```

## Useful Make Commands

```bash
make up          # Start Docker services
make down        # Stop Docker services
make install     # Install all dependencies
make ingest      # Ingest demo content
make serve       # Start backend
make test        # Run tests
make lint        # Lint backend
make format      # Format backend code
make widget      # Build widget
make web         # Start web dev server
make clean       # Remove build artifacts
make dev-setup   # Quick dev environment
make docker-logs # Watch Docker logs
```

## Code Style

**Python:** `ruff format` (Black-compatible)  
**TypeScript:** Prettier (via Next.js)  
**General:** 2-space indents, semicolons for TS

## Git Workflow

```bash
# Create branch
git checkout -b feat/new-feature

# Make changes, test
pytest
npm run test

# Commit
git commit -m "feat: add new feature"

# Push
git push origin feat/new-feature

# Create PR on GitHub
```

## Troubleshooting

**"psycopg" import error:**
```bash
pip install psycopg[binary]
```

**"uvicorn not found":**
```bash
cd backend && source venv/bin/activate
pip install uvicorn fastapi
```

**Widget not loading:**
- Check widget build: `ls widget/dist/widget.js`
- Check web is loading script: browser DevTools → Network
- Check CORS: backend logs

**Postgres connection refused:**
```bash
docker compose up -d
docker compose logs postgres
# Wait ~10s for Postgres to start
```

**Rate limit errors in testing:**
- Reset in-memory limiter by restarting backend
- Or set higher limits in .env

**Tests failing with "chunks not found":**
```bash
# Re-ingest demo data
python -m app.ingest --client sparklenest --source ./clients/sparklenest/content
```

## Environment Variables

Key variables in `.env`:

| Variable | Default | Usage |
|----------|---------|-------|
| `LLM_PROVIDER` | gemini | LLM to use (gemini, openai) |
| `GOOGLE_API_KEY` | - | Google Gemini API key (FREE, 60 req/min) |
| `OPENAI_API_KEY` | - | OpenAI API key (optional, paid) |
| `DATABASE_URL` | localhost:5432 | Postgres connection |
| `ADMIN_USERNAME` | admin | Admin dashboard auth |
| `ADMIN_PASSWORD` | changeme | Admin dashboard auth |
| `RATE_LIMIT_PER_IP_PER_MINUTE` | 20 | IP rate limit |
| `RATE_LIMIT_PER_SESSION_PER_DAY` | 100 | Session rate limit |
