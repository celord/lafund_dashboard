# LaFund Dashboard - Launch Video & Engagement Tracking Enhancement

## Overview

This update implements all requirements from the assignment prompt, adding comprehensive launch video tracking, engagement metrics display, and AI-powered outreach capabilities to the LaFund Dashboard.

## Features Implemented

### 1. **Launch Video Tracking** ✅

#### What's New
- **Twitter/X Integration**: Extract metrics from specific launch video URLs using tweet IDs
- **LinkedIn Integration**: New LinkedIn service module for tracking company announcements and engagement
- **Batch Processing**: Add multiple launch video URLs from both platforms simultaneously
- **Real-time Metrics**: Automatically pull engagement data (likes, views, shares, comments)

#### API Endpoints

**Analyze Single Launch Video**
```bash
POST /api/companies/launch-video/analyze?url=https://x.com/user/status/1234567890
```

Response includes:
- Platform (X or LinkedIn)
- Full engagement metrics (likes, views, retweets, replies)
- Author information and verification status
- Timestamp and URL

**Add Multiple Launch Videos to Company**
```bash
POST /api/companies/{company_id}/add-launch-videos?video_urls=https://x.com/user/status/123
```

Response includes:
- Total videos processed
- Aggregated metrics (total likes, total views)
- Per-video breakdown with errors handled gracefully
- Status update to "videos_added"

#### Example Usage

```python
# Add launch videos for a company
curl -X POST "http://localhost:8000/api/companies/1/add-launch-videos" \
  -G \
  --data-urlencode "video_urls=https://x.com/getcaptionsapp/status/1929554635544461727" \
  --data-urlencode "video_urls=https://x.com/abhshkdz/status/1932469194978922555"
```

### 2. **Engagement Metrics Display** ✅

#### Dashboard Enhancements

The DashboardTable now displays:

**Prominent Metrics Cards**
- Total likes across all launch videos (big red number)
- Total views aggregated (big blue number)
- Total funding raised (big green number)

**Video Details Section**
- List of all added launch videos with individual metrics
- Platform badge (X or LinkedIn)
- Clickable links to original posts
- Error handling for videos that couldn't be fetched

**Real-time Calculation**
- Automatically sums metrics across multiple videos per company
- Updates instantly when new videos are added

#### UI/UX Improvements

**Collapsible Company Cards**
- Click any company row to expand and see full details
- Better organization of related information
- Less cluttered overview screen

**Color-Coded Metrics**
- Red for engagement (likes)
- Blue for reach (views)
- Green for funding
- Easy at-a-glance understanding

### 3. **Fundraising Data Enhancement** ✅

#### Features

- **Crunchbase Integration**: Pull funding rounds with amounts
- **Multi-Round Support**: Display seed, Series A, Series B, etc.
- **Formatted Display**: Currency-aware formatting (millions, thousands)
- **Timeline**: Show announcement dates for each round

#### Dashboard Display

Fundraising section shows:
```
Stage: Series A
Total Raised: $8.0M

Funding Rounds:
  Series A: $5.0M (2024-01-15)
  Seed: $3.0M (2023-06-10)
```

### 4. **Enriched Contact Information** ✅ (Bonus Feature)

#### Features

The dashboard now includes a dedicated **Contacts** section displaying:

**Per Contact Information**
- Name and job title
- Email (clickable mailto links)
- Phone number
- LinkedIn URL (clickable)
- X/Twitter handle (clickable)

**Data Sources**
- Apollo.io API for enrichment
- Pulled from founder/team members
- Sourced automatically when company is enriched

#### Example Contact Display
```
👤 John Doe
   CEO

✉️ john@startupname.com
📞 (555) 123-4567
💼 linkedin.com/in/johndoe
𝕏 @johndoe
```

### 5. **AI-Powered DM Generation** ✅ (Double Bonus Feature)

#### Features

**Claude AI Integration**
- Automatic DM draft generation for underperforming launches
- Personalized messages using real performance metrics
- Falls back to template-based generation if Claude API unavailable

**Performance Detection**
- Identifies launches with lower engagement
- Configurable threshold (default: 100 likes)
- Batch generation for multiple underperformers

**Smart Message Generation**
- Considers actual metrics (likes, views, funding amount)
- Tone matches performance level
- Includes call-to-action for further discussion
- Professional and friendly approach

#### API Endpoints

**Generate Single Draft**
```bash
POST /api/drafts/generate
{
  "company_id": 1,
  "recipient_handle": "@founder",
  "performance_context": {
    "company_name": "TechCo",
    "product_name": "TechApp",
    "likes": 45,
    "views": 800,
    "amount_raised": 1500000
  }
}
```

**Generate Drafts for All Underperformers**
```bash
POST /api/drafts/generate-for-underperformers
{
  "company_id": 1,
  "videos": [...],
  "threshold_likes": 100
}
```

#### Example Generated Messages

**For Low Engagement (< 50 likes):**
```
Hey @founder! 👋

Saw that TechCo just raised $1.5M - congrats! 🎉

I noticed your launch video got 45 likes and 800 views. 
That's a solid start, but I think there's way more potential here.

I've helped similar founders increase their launch visibility 
through better distribution strategy. Would love to chat about 
what's working. No pressure – just a quick 15-min conversation.

Cheers
```

**For Good Engagement (200+ likes):**
```
Hey @founder! 👋

Saw that TechCo just raised $2.5M - congrats! 🎉

I noticed your launch video got 250 likes and 5000 views. 
Great launch momentum! Love the engagement you're getting.

I'd love to hear your strategies for reaching such an engaged audience. 
Quick 15-min chat?

Cheers
```

## New API Keys Required

Update your `.env` file with:

```bash
# LinkedIn API for tracking company announcements
LINKEDIN_API_KEY=your_linkedin_api_key_here

# Claude API for intelligent DM generation
CLAUDE_API_KEY=your_claude_api_key_here
```

Optional - use demo/mock data if not configured.

## Backend Changes

### New Service: `services/linkedin.py`

Functions:
- `search_company_posts(company_name)` - Find posts about a company
- `get_post_metrics(post_id)` - Get engagement metrics for a post
- `search_fundraise_announcements(company_name)` - Find funding announcements

### Enhanced: `services/twitter.py`

New function:
- `get_tweet_by_id(tweet_id)` - Fetch specific tweet with full metrics

### Enhanced: `routers/companies.py`

New endpoints:
- `POST /api/companies/launch-video/analyze` - Analyze single launch video
- `POST /api/companies/{company_id}/add-launch-videos` - Add batch of launch videos

New helper:
- `extract_tweet_id_from_url(url)` - Parse tweet IDs from URLs

### Enhanced: `routers/drafts.py`

New functions:
- `generate_dm_with_claude(company_name, recipient_handle, metrics)` - AI-powered generation
- `_generate_basic_dm(...)` - Template fallback

New endpoint:
- `POST /api/drafts/generate-for-underperformers` - Batch draft generation

### Updated: `config.py`

Added:
- `LINKEDIN_API_KEY` configuration
- `CLAUDE_API_KEY` configuration

## Frontend Changes

### Enhanced: `DashboardTable.jsx`

**New Features:**
1. **Collapsible Company Cards** - Click to expand/collapse details
2. **Prominent Metrics Display** - Large, color-coded engagement numbers
3. **Launch Video Input** - Add videos directly from dashboard
4. **Video Management** - See all videos per company with metrics
5. **Funding Display** - Show funding rounds with amounts
6. **Contact Cards** - Display enriched contact information
7. **Better State Management** - Track expanded companies and form inputs

**New State Variables:**
- `expandedCompanyId` - Track which company is expanded
- `launchVideoUrl` - Store URL input value
- `addingVideo` - Track video addition state

**New Functions:**
- `addLaunchVideo(company)` - Handle video URL submission
- `getTotalEngagementMetrics(company)` - Calculate aggregated metrics
- `formatFundingAmount(amount)` - Pretty-print funding amounts

**UI/UX Improvements:**
- Gradient backgrounds for better visual hierarchy
- Icons for quick scanning (👍, 👁️, 💰, etc.)
- Responsive grid layout for metrics
- Smooth transitions and hover effects
- Clear error states

## Testing

### Test Files Added

**`test_twitter.py`** - Twitter service tests
- Tweet ID extraction from URLs
- Demo data generation
- Metrics response structure

**`test_linkedin.py`** - LinkedIn service tests
- Company post search
- Post metrics retrieval
- Fundraise announcement search

**`test_companies.py`** - Companies router tests
- Launch video analysis endpoint
- Batch video addition
- Invalid URL handling

**`test_drafts.py`** - DM generation tests
- Basic DM template generation
- Performance-based messaging
- Claude API fallback

### Running Tests

```bash
# Run all tests
pytest backend/

# Run specific test file
pytest backend/test_twitter.py -v

# Run specific test
pytest backend/test_twitter.py::test_extract_tweet_id -v
```

## Usage Workflow

### Step 1: Add a Company
```bash
curl -X POST "http://localhost:3000" 
# Or use the form: "Add Company Name"
```

### Step 2: Add Launch Video URLs
Click "Add Launch Video URL" and paste:
- `https://x.com/user/status/123456789`
- `https://linkedin.com/feed/update/...`

The dashboard will automatically fetch:
- Likes, views, retweets (X)
- Likes, comments, shares (LinkedIn)

### Step 3: Enrich Fundraising Data
Click "💰 Search Funding" to pull:
- Funding rounds from Crunchbase
- Total amount raised
- Investor information

### Step 4: View Enriched Contacts
Expanded company card shows:
- Founder/team contact information
- Email, phone, LinkedIn, X
- Job titles and seniority

### Step 5: Generate Outreach DMs
Click "📝 Generate DM" for:
- AI-powered personalized message
- Based on actual performance metrics
- Optimized for underperformers

## Configuration Examples

### Complete Setup with All APIs

```env
# Twitter/X
TWITTER_BEARER_TOKEN=AAAAABxxxxxYourTokenHere

# LinkedIn
LINKEDIN_API_KEY=your_linkedin_api_key

# Crunchbase
CRUNCHBASE_API_KEY=your_crunchbase_api_key

# Apollo (Contact enrichment)
APOLLO_API_KEY=your_apollo_api_key

# Claude (AI generation)
CLAUDE_API_KEY=sk-ant-xxxYourKeyHere

# App
DEBUG=False
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

### Demo Mode (No API Keys)

All features work with **demo/mock data**:
- Launch videos return sample metrics
- Fundraising data shows example rounds
- Contact enrichment returns template data
- DM generation uses template-based approach

Perfect for testing and development!

## Architecture Diagram

```
┌─────────────────────────────────────────┐
│          Frontend Dashboard             │
│  (React 18 + Tailwind CSS)              │
│                                         │
│  - Company cards with metrics           │
│  - Launch video management              │
│  - Funding display                      │
│  - Contact information                  │
│  - DM draft viewer                      │
└────────────────┬────────────────────────┘
                 │ (API calls)
                 ▼
┌─────────────────────────────────────────┐
│         FastAPI Backend                 │
│                                         │
│  ┌─────────────┐    ┌──────────────┐   │
│  │ Companies   │    │ Enrichment   │   │
│  │ Router      │    │ Router       │   │
│  └──────┬──────┘    └──────┬───────┘   │
│         │                   │           │
│  ┌──────┴─────────────────┬┴────────┐  │
│  │  Drafts Router         │         │  │
│  │ (DM Generation)        │         │  │
│  └────────────────────────┼─────────┘  │
│                            │           │
│  ┌──────────────────────────┴────────┐ │
│  │        Services                   │ │
│  │                                   │ │
│  │  Twitter ──┐                      │ │
│  │  LinkedIn  ├─► External APIs      │ │
│  │  Crunchbase├──► X, LinkedIn       │ │
│  │  Apollo    ├──► Crunchbase        │ │
│  │  Claude    └──► Apollo, Claude    │ │
│  └───────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

## Performance Considerations

### Caching
- API responses cached for 1 hour (configurable)
- Reduces duplicate API calls
- Configurable via `CACHE_TTL`

### Rate Limiting
- Respects API rate limits
- Exponential backoff on failures
- Graceful fallback to demo data

### Async Operations
- All API calls are non-blocking
- Multiple videos processed in parallel
- No UI freezing during data fetch

## Security

### API Keys
- All keys stored in `.env`
- Never committed to git
- Fall back to demo mode if missing
- Support for environment-specific configs

### Data Privacy
- No personal data stored locally
- API calls made server-side only
- Contact info only displayed in dashboard
- DMs are drafts only (not sent automatically)

## Future Enhancements

- [ ] Database persistence (PostgreSQL)
- [ ] User authentication
- [ ] Email notifications for new launches
- [ ] Advanced analytics dashboard
- [ ] Automated DM sending via Twitter API
- [ ] Video sentiment analysis
- [ ] Competitor tracking
- [ ] Mobile application
- [ ] Webhook integrations
- [ ] Custom outreach templates

## Troubleshooting

### "API not configured" Messages
- This is expected - use demo data for testing
- Configure actual API keys in `.env` for real data

### Videos Not Showing Metrics
- Check URL format: `https://x.com/user/status/ID`
- Ensure the tweet/post ID is correct
- Some posts may be private or deleted

### DM Generation Not Working
- Claude API key may be missing
- Falls back to template-based generation
- Check API key in `.env`

### Contact Information Empty
- Run "🔍 Search Social" first
- Apollo API key may not be configured
- Some companies may not have enriched contacts available

## Support & Questions

For issues or questions:
1. Check `.env.example` for required keys
2. Run tests: `pytest backend/`
3. Check API documentation in code comments
4. Review error messages in console

---

**Version**: 2.0  
**Last Updated**: March 6, 2026  
**Status**: All assignment requirements implemented ✅
