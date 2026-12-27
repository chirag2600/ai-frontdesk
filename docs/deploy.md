# Deployment Guide

## Overview

- **Backend**: Render.com or Railway
- **Database**: Supabase (Postgres + pgvector)
- **Widget + Web**: Vercel
- **Automation**: n8n (self-hosted or cloud)

## Prerequisites

- GitHub repo with this code
- Render/Railway account (free tier available)
- Supabase account (free tier)
- Vercel account (free tier)
- OpenAI API key (or Gemini)
- Google Sheets service account (optional)
- n8n webhook URL (optional)

## Backend Deployment (Render)

1. **Create Postgres on Supabase**
   - Create new project
   - Note: `postgresql://...` connection string
   - Run SQL from `backend/scripts/init.sql` in SQL editor

2. **Deploy backend to Render**
   - New → Web Service
   - Connect GitHub repo
   - Runtime: `Python 3.12`
   - Build command: `pip install -r backend/requirements.txt`
   - Start command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Environment variables:
     ```
     DATABASE_URL=postgresql://...
     LLM_PROVIDER=openai
     OPENAI_API_KEY=sk-...
     ADMIN_USERNAME=admin
     ADMIN_PASSWORD=...
     ```
   - Deploy

3. **Test**
   - `curl https://your-render-app.onrender.com/health`

## Database Migration (Supabase)

1. Copy `backend/scripts/init.sql`
2. In Supabase console: SQL Editor → New Query
3. Paste and execute
4. Tables created: `chunks`, `conversations`, `leads`, `usage_logs`, `webhook_dead_letter`

## Widget + Web Deployment (Vercel)

1. **Build widget**
   ```bash
   cd widget
   npm run build
   ```
   Creates `dist/widget.js`

2. **Deploy web to Vercel**
   - New project → Import Git repo
   - Framework: `Next.js`
   - Root Directory: `web`
   - Environment: none needed (web calls backend at API_URL)
   - Deploy

3. **Update widget URL in web/app/layout.tsx**
   ```tsx
   <script src="https://your-vercel-app.vercel.app/api/widget" data-client="sparklenest" defer></script>
   ```

## Google Sheets Integration (Optional)

1. Create Google Cloud project
2. Enable Sheets API
3. Create service account → download JSON key
4. Share Sheet with service account email
5. Set env var: `GOOGLE_SHEETS_KEY=/path/to/key.json` and `SPARKLENEST_SHEET_ID=...`

## n8n Webhook (Optional)

1. Create n8n account or self-host
2. Create webhook trigger
3. Connect to Google Sheets append + email
4. Set env vars:
   ```
   N8N_WEBHOOK_URL=https://your-n8n.com/webhook/leads
   N8N_WEBHOOK_SECRET=shared-secret
   ```

## DNS & Custom Domain

**For web + widget together:**
- Point `yourdomain.com` → Vercel
- Backend is `api.yourdomain.com` → Render (or env var switch)

**For separate domains:**
- `app.yourdomain.com` → Vercel (web + widget)
- `api.yourdomain.com` → Render (backend)

## Monitoring

Backend admin dashboard:
```
https://your-render-app.onrender.com/admin/sparklenest/dashboard
# HTTP Basic Auth: admin / password
```

## Cost Estimate (1,000 chats/month)

| Service | Cost |
|---------|------|
| Render (hobby plan) | $7 |
| Supabase (free tier) | $0 |
| Vercel (free tier) | $0 |
| OpenAI embeddings + chat | $5–10 |
| **Total** | **~$12–17/month** |

Scale up:
- Render hobby → pro ($12–25)
- Supabase: $25/month for production
- Vercel: $20/month for increased bandwidth

## Backup & Recovery

**Database backup:**
```bash
# From Supabase: Settings → Database → Backups
# Download weekly snapshots
```

**Code backup:**
- Push to GitHub (automatic)

## Rollback

1. Render: Deploy History → Redeploy previous version
2. Vercel: Deployments → Redeploy
3. Database: Supabase Backups → Restore

## LLM Setup

**Use Google Gemini (FREE - Recommended)**:
1. Get key: https://ai.google.dev
2. Add to env: `GOOGLE_API_KEY=...`
3. Set: `LLM_PROVIDER=gemini`
4. Limit: 60 requests/minute (perfect for most businesses)

**Upgrade to OpenAI (Optional - Paid)**:
- Get key: https://platform.openai.com/api/keys
- Add to env: `OPENAI_API_KEY=...`
- Set: `LLM_PROVIDER=openai`
- Cost: ~$5–10/month for 1,000 chats

## Troubleshooting

**Widget shows 404:**
- Check CORS on backend: allowed_origins in config.yaml
- Check widget URL in layout.tsx

**Chat returns errors:**
- Check API_URL and client_id in widget config
- Check backend logs: `Render > Logs`
- Check LLM_PROVIDER is set (default: gemini)

**No leads in Sheets:**
- Verify GOOGLE_SHEETS_KEY and SPARKLENEST_SHEET_ID
- Check webhook_dead_letter table for errors

**Rate limit errors:**
- Adjust RATE_LIMIT_PER_IP_PER_MINUTE in env vars
