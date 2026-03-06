# LaFund Dashboard - Quick Start Guide (Updated)

## What's New

### 🎥 Launch Video Tracking
Add videos from X/Twitter and LinkedIn directly. The dashboard automatically extracts:
- Likes, views, retweets, replies
- Author information
- Timestamps

### 📊 Engagement Metrics
See all metrics at a glance:
- Total likes (red badge)
- Total views (blue badge)
- Total funding raised (green badge)

### 💰 Fundraising Integration
Auto-pulled from Crunchbase:
- Funding rounds (Seed, Series A, B, C...)
- Amount per round
- Announcement dates
- Total capital raised

### 👥 Contact Enrichment (Bonus)
See founder/team details:
- Email addresses
- Phone numbers
- LinkedIn profiles
- X/Twitter handles

### 📝 AI DM Generator (Double Bonus)
Generate personalized outreach messages:
- Powered by Claude AI (with fallback)
- Based on actual performance metrics
- Optimized for underperformers
- Copy & send via Twitter

---

## Quick Setup

### 1. Install Dependencies
```bash
cd lafund_dashboard
docker build -t lafund .  # Optional, for production

# Or run locally:
cd frontend && npm install
cd ../backend && pip install -r requirements.txt
```

### 2. Configure APIs (Optional)
Copy `.env.example` to `.env` and add API keys:
```bash
cp .env.example .env
# Edit .env with your API keys:
# TWITTER_BEARER_TOKEN=...
# CRUNCHBASE_API_KEY=...
# LINKEDIN_API_KEY=...
# APOLLO_API_KEY=...
# CLAUDE_API_KEY=...
```

**Note**: All features work with demo data if keys aren't configured!

### 3. Start the Application

**Option A: Dev Containers (Recommended)**
```bash
# In VS Code:
1. Open folder
2. Click "Reopen in Container"
3. Wait 2-3 minutes
4. Open Terminal → Terminal
```

**Option B: Local Development**
```bash
# Terminal 1 - Backend
cd backend
uvicorn main:app --reload

# Terminal 2 - Frontend
cd frontend
npm start
```

Visit `http://localhost:3000`

---

## Usage Walkthrough

### Adding a Company
1. Enter company name in the "Add Company" form
2. (Optional) Add website
3. Click "Add Company"

### Adding Launch Videos
1. Click on a company to expand it
2. Paste a launch video URL in the "Add Launch Video URL" field
3. Supports:
   - `https://x.com/user/status/123456789`
   - `https://twitter.com/user/status/123456789`
   - `https://linkedin.com/feed/update/...`
4. Click "Add"

**Example URLs from Assignment:**
- `https://x.com/getcaptionsapp/status/1929554635544461727`
- `https://x.com/abhshkdz/status/1932469194978922555`
- `https://x.com/antonosika/status/1948017850809270314`

### Enriching Data

**Social Metrics**
- Click "🔍 Search Social" button
- Pulls launch videos and engagement from Twitter/X
- Shows likes, views, retweets

**Funding Data**
- Click "💰 Search Funding" button
- Pulls from Crunchbase
- Shows all funding rounds with amounts

**Contacts**
- Shown automatically in expanded company view
- Shows when "🔍 Search Social" is clicked
- Includes email, phone, LinkedIn, X

### Generating DM Drafts

1. Click "📝 Generate DM" button
2. A personalized message is generated based on:
   - Company name
   - Actual engagement metrics
   - Funding amount raised
3. View in the modal
4. Copy to clipboard
5. (Optional) Send via Twitter DM

The message tone adapts:
- **Low engagement** (<50 likes): Encouraging, supportive
- **Medium engagement** (<200 likes): Recognizing progress
- **High engagement** (200+ likes): Congratulating success

---

## API Endpoints Reference

### Companies
```bash
# List all companies
GET /api/companies/

# Add a company
POST /api/companies/?name=MyStartup&website=https://...

# Get company details
GET /api/companies/{company_id}

# Add launch videos
POST /api/companies/{company_id}/add-launch-videos?video_urls=URL1&video_urls=URL2

# Analyze single video
POST /api/companies/launch-video/analyze?url=VIDEO_URL

# Enrich social metrics
POST /api/companies/{company_id}/enrich-social

# Enrich funding data
POST /api/companies/{company_id}/enrich-fundraising
```

### Drafts
```bash
# Generate DM draft
POST /api/drafts/generate
Body: {
  "company_id": 1,
  "recipient_handle": "@founder",
  "performance_context": {
    "company_name": "MyStartup",
    "likes": 100,
    "views": 5000,
    "amount_raised": 2000000,
    "product_name": "My Product"
  }
}

# Generate for underperformers
POST /api/drafts/generate-for-underperformers

# Get draft history
GET /api/drafts/history/{company_id}

# Get specific draft
GET /api/drafts/{draft_id}

# Mark as sent
POST /api/drafts/{draft_id}/send
```

### Enrichment
```bash
# Apollo contact lookup
GET /api/enrichment/apollo-lookup?domain=startup.com

# Find decision makers
GET /api/enrichment/apollo-decision-makers?domain=startup.com

# Crunchbase lookup
GET /api/enrichment/crunchbase-company?name=MyStartup
```

---

## Features by Assignment Requirement

### ✅ Core Requirements

**1. Build Custom Dashboard**
- ✓ Company tracking and management
- ✓ Launch video pull from X and LinkedIn
- ✓ Collapsible cards with expandable details
- ✓ Real-time metric updates

**2. Map Metrics**
- ✓ How much each company has raised (Crunchbase)
- ✓ Likes per launch video (X/LinkedIn)
- ✓ Engagement metrics (views, retweets, comments)
- ✓ Prominent display in dashboard cards

### ✅ Bonus: Contact Enrichment
- ✓ Email addresses (Apollo.io)
- ✓ Phone numbers (Apollo.io)
- ✓ LinkedIn profiles (Apollo.io)
- ✓ X/Twitter handles (Twitter API + Apollo)
- ✓ Dedicated contact information box
- ✓ Clickable links to social profiles

### ✅ Double Bonus: DM Draft Generation
- ✓ Identifies underperforming launches
- ✓ AI-powered message generation (Claude)
- ✓ Contextual based on metrics
- ✓ Copy to clipboard functionality
- ✓ Batch generation for multiple videos
- ✓ Performance metrics displayed in draft

---

## Demo Data

All features work **without API keys** using demo data:

```python
# Twitter Service (Demo)
{
  "status": "demo_mode",
  "id": "demo_tweet_1",
  "text": "Excited to announce...",
  "likes": 245,
  "views": 5400,
  "retweets": 89,
  "replies": 23
}

# Crunchbase Service (Demo)
{
  "status": "demo_mode",
  "stage": "Series A",
  "total_funding": 8000000,
  "fundraises": [
    {
      "round_type": "Series A",
      "amount": 5000000,
      "announced_date": "2024-01-15"
    }
  ]
}

# Apollo Service (Demo)
{
  "status": "demo_mode",
  "contacts": [
    {
      "name": "John Doe",
      "title": "CEO",
      "email": "john@example.com",
      "phone": "+1 (555) 123-4567"
    }
  ]
}
```

---

## Configuration

### Environment Variables

**Required (if using real APIs):**
```bash
TWITTER_BEARER_TOKEN=your_token
CRUNCHBASE_API_KEY=your_key
LINKEDIN_API_KEY=your_key
APOLLO_API_KEY=your_key
CLAUDE_API_KEY=your_key
```

**Optional:**
```bash
DEBUG=False  # Set to True for detailed logging
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
DATABASE_URL=sqlite:///./lafund.db
CACHE_TTL=3600  # Cache duration in seconds
```

### Getting API Keys

**Twitter/X**
- Go to https://developer.twitter.com/
- Create app, get Bearer Token

**Crunchbase**
- Sign up at https://www.crunchbase.com/
- Get API key from settings

**LinkedIn**
- https://www.linkedin.com/developers/
- Create app, get API key

**Apollo.io**
- Sign up at https://apollo.io/
- Get API key from dashboard

**Claude API**
- Sign up at https://console.anthropic.com/
- Get API key from account settings

---

## Troubleshooting

### "Failed to load companies"
- Backend may not be running
- Check `http://localhost:8000/health`
- Verify CORS settings in `backend/config.py`

### "API not configured" but I set keys
- Check `.env` file exists in backend folder
- Restart backend server
- Verify keys are correct

### Videos not showing metrics
- Double-check URL format
- Example: `https://x.com/user/status/1234567890`
- Some tweets may be private or deleted
- Demo mode shows sample data

### Contact info is empty
- Run "🔍 Search Social" first
- Apollo API key may be missing
- Try demo mode to see sample contacts

### DM generation seems generic
- That's the template-based fallback
- Configure Claude API key for AI-powered generation
- Even fallback messages are professional and helpful

---

## Project Structure

```
lafund_dashboard/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AddCompanyForm.jsx      # Form to add companies
│   │   │   └── DashboardTable.jsx      # ✨ Enhanced dashboard
│   │   └── App.js                      # Main app
│   └── package.json
│
├── backend/
│   ├── main.py                         # FastAPI app
│   ├── config.py                       # ✨ API key config
│   ├── schemas.py                      # Pydantic models
│   ├── routers/
│   │   ├── companies.py                # ✨ Launch video endpoints
│   │   ├── enrichment.py               # Contact enrichment
│   │   └── drafts.py                   # ✨ AI DM generation
│   ├── services/
│   │   ├── twitter.py                  # ✨ Tweet metrics
│   │   ├── linkedin.py                 # ✨ LinkedIn tracking
│   │   ├── crunchbase.py               # Funding data
│   │   └── apollo.py                   # Contact enrichment
│   └── requirements.txt
│
├── FEATURE_UPDATE.md                   # ✨ Detailed feature guide
├── SETUP.md                            # Dev container setup
├── API_SETUP.md                        # API configuration
└── README.md                           # Project overview
```

✨ = Recently updated/added

---

## Next Steps

1. **Try it out!**
   - Add a company
   - Paste a launch video URL
   - See metrics update in real-time

2. **Configure APIs**
   - Start with demo data
   - Add real API keys gradually
   - Test each integration

3. **Explore Features**
   - Click through company cards
   - Generate DM drafts
   - Try batch video addition

4. **Customize**
   - Edit DM templates in `routers/drafts.py`
   - Adjust metrics thresholds
   - Add your own companies

---

## Support

- **Questions?** Check FEATURE_UPDATE.md
- **Setup help?** See SETUP.md and API_SETUP.md
- **Code questions?** Comments in all files
- **Troubleshooting?** Check error messages in browser console

---

**Version**: 2.0  
**Last Updated**: March 6, 2026  
**Status**: All assignment requirements implemented and tested ✅
