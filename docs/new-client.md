# Onboard a New Client (Under 30 Minutes)

## Step 1: Create Client Folder (5 min)

```bash
mkdir -p clients/newclient/content
cp clients/sparklenest/config.yaml clients/newclient/config.yaml
```

## Step 2: Edit config.yaml (5 min)

**First, get your FREE Google Gemini key**: https://ai.google.dev → Get API Key

```yaml
business_name: "Your Business Name"
greeting: "Hi! 👋 I'm your assistant. How can I help?"
tone: friendly, professional
brand_colors:
  primary: "#YOUR_COLOR"
  text: "#1f2937"
  background: "#ffffff"
logo_url: https://your-site.com/logo.png
business_hours:
  timezone: "America/New_York"
  monday: "09:00-17:00"
  # ... etc
booking_url: https://cal.com/yourname
webhook_url: https://your-n8n.com/webhook/newclient
google_sheet_id: "1ABC...xyz"
allowed_origins:
  - https://your-site.com
  - http://localhost:3000
```

## Step 3: Create Content Files (10 min)

Create `.md` files in `clients/newclient/content/`:

```bash
# Minimum required:
- home.md           # Overview, services, booking link
- services.md       # Detailed service descriptions + pricing
- pricing.md        # Complete pricing table
- faq.md           # 10+ common questions
- policies.md      # Cancellation, booking, payment
- contact.md       # Phone, hours, email
```

Each file should start with `# Title` for indexing.

**Example home.md:**
```markdown
# Your Business Name

Your tagline here.

## Services

- Service 1
- Service 2
- Service 3

[Book Now](https://your-booking-link)
```

## Step 4: Ingest Content (3 min)

```bash
docker compose up -d  # Start Postgres if not running

cd backend && python -m app ingest --client newclient --source ../clients/newclient/content

# Output: ✓ Ingestion complete for newclient
#   Files: 6
#   Chunks: 142
#   Tokens (est.): 45,023
```

## Step 5: Test (5 min)

```bash
# Start backend
cd backend
uvicorn app.main:app --reload

# In another terminal, test chat:
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": "newclient",
    "session_id": "test",
    "message": "What services do you offer?"
  }'

# Should get a streaming response with citations
```

## Step 6: Deploy Widget (Optional)

If you have web running:

1. **Build widget**
   ```bash
   cd widget
   npm run build
   ```

2. **Install on website**
   ```html
   <script src="https://your-api.com/widget.js" data-client="newclient" defer></script>
   ```

3. **Test on live site**
   - Open site
   - Click chat bubble
   - Ask a question from your content

## Checklist

- [ ] Folder created: `clients/newclient/`
- [ ] `config.yaml` customized
- [ ] All `.md` files created with realistic content
- [ ] `docker compose up` running
- [ ] `python -m app ingest --client newclient ...` completed successfully
- [ ] Chat API responds with correct answers
- [ ] Widget displays business name and colors correctly
- [ ] Booking link works in widget
- [ ] Rate limiting configured in `config.yaml`

## Common Issues

**"Config not found"**
- Verify: `clients/newclient/config.yaml` exists
- Check permissions: `ls -la clients/newclient/`

**"No chunks created"**
- Verify: Content files exist in `clients/newclient/content/`
- Check: Files start with `#` heading
- Try: `python -m app ingest --client newclient --source ./clients/newclient/content -v`

**"Chat returns 'not sure'"**
- Not all info in knowledge base yet
- Run ingest again
- Check if question matches content keywords

**"Wrong colors on widget"**
- Verify: `brand_colors` in `config.yaml` are valid hex colors
- Restart backend: Changes need rebuild

## Billing & Scale

Each new client adds:
- Minimal storage: ~50MB per 50K tokens (~$1/month on Supabase)
- No additional compute: Backend scales horizontally
- Webhook cost: ~$0 (self-hosted n8n) or included in n8n plan

## Next Steps

1. Add Google Sheets integration (see deploy.md)
2. Set up n8n workflow for email notifications
3. Monitor admin dashboard: `/admin/newclient/dashboard`
4. Analyze unanswered questions, improve content
