# API Integration Examples

This guide shows how to configure and use each API integration.

## Twitter/X API Setup

### Get Your Bearer Token

1. Go to https://developer.twitter.com/en/portal/dashboard
2. Create a Project and App
3. Go to "Keys and tokens"
4. Copy the "Bearer Token"

### Add to .env
```bash
TWITTER_BEARER_TOKEN=your_bearer_token_here
```

### Example Usage

```python
from services import twitter

# Search for launch videos
results = await twitter.search_launch_videos("TechStartup")
# Returns: videos_found, engagement metrics (likes, views, etc.)

# Get engagement for specific tweet
metrics = await twitter.get_engagement_metrics("1234567890")
# Returns: likes, retweets, replies, views

# Search for fundraise mentions
mentions = await twitter.search_company_mention("TechStartup")
# Returns: recent mentions of fundraises/funding rounds
```

## Crunchbase API Setup

### Get Your API Key

1. Go to https://crunchbase.com/api
2. Sign up or log in
3. Create an API app
4. Copy your API key

### Add to .env
```bash
CRUNCHBASE_API_KEY=your_api_key_here
```

### Example Usage

```python
from services import crunchbase

# Search for a company
data = await crunchbase.search_fundraise("TechStartup")
# Returns: fundraising rounds, amount raised, investors, stage

# Get detailed company info
details = await crunchbase.get_company_details("company-uuid")
# Returns: full company profile with historical funding

# Search by sector
companies = await crunchbase.get_sector_companies("AI", limit=10)
# Returns: companies in a specific sector
```

## Apollo.io API Setup

### Get Your API Key

1. Go to https://apollo.io
2. Sign up for an account
3. Go to Settings → API
4. Copy your API key

### Add to .env
```bash
APOLLO_API_KEY=your_api_key_here
```

### Example Usage

```python
from services import apollo

# Enrich company contacts
contacts = await apollo.enrich_company_contacts("example.com")
# Returns: founders, decision makers with email, phone, LinkedIn

# Find decision makers
decision_makers = await apollo.find_company_decision_makers("example.com")
# Returns: founders, C-suite with contact info

# Search by email
person = await apollo.search_founder_by_email("founder@example.com")
# Returns: person's profile with company info
```

## Using Multiple APIs Together

Here's an example workflow:

```python
# 1. Find a company's fundraising info
fundraise = await crunchbase.search_fundraise("NewStartup")

# 2. Get their contact info
contacts = await apollo.enrich_company_contacts(fundraise["website"])

# 3. Search for their launch video on Twitter
videos = await twitter.search_launch_videos("NewStartup")

# 4. Generate outreach message
from routers import drafts
dm = await drafts.generate_dm_draft(
    company_id=1,
    recipient_handle=contacts[0]["twitter"],
    performance_context={
        "company_name": fundraise["company_name"],
        "amount_raised": fundraise["total_funding"],
        "likes": videos["tweets"][0]["likes"],
        "views": videos["tweets"][0]["views"]
    }
)
```

## Free Alternatives & Workarounds

If you don't want to pay for APIs, consider these options:

### For Twitter Data
- Use the free Twitter API v2 (limited endpoints)
- Scrape with Firecrawl (AI-friendly crawler)
- Manual data entry for important accounts

### For Crunchbase Data
- Use Crunchbase free tier (limited results)
- Scrape Y Combinator's public listings
- Partner with VCs/angels for data access

### For Contact Enrichment
- Use Hunter.io free tier (limited lookups)
- Scrape LinkedIn with proper ToS compliance
- Use public GitHub profiles for technical founders
- Manual research via LinkedIn/company websites

## Rate Limiting & Best Practices

### Twitter API
- Default: 300 requests / 15 minutes
- Use exponential backoff for retries
- Cache results for 1 hour minimum

### Crunchbase API
- Varies by plan (check your tier)
- Batch requests when possible
- Cache company data for 24 hours

### Apollo API
- Varies by plan
- Monitor usage in dashboard
- Use decision-maker search sparingly

## Error Handling Example

```python
from services import twitter, crunchbase
from config import settings

async def safe_search(company_name: str):
    try:
        # Try Crunchbase first
        fundraise = await crunchbase.search_fundraise(company_name)
        
        # Then get Twitter data
        social = await twitter.search_launch_videos(company_name)
        
        return {
            "fundraise": fundraise,
            "social": social
        }
    
    except twitter.TwitterAPIError as e:
        print(f"Twitter error: {e}")
        # Fall back to cached data or mock data
        return {"error": str(e)}
    
    except crunchbase.CrunchbaseAPIError as e:
        print(f"Crunchbase error: {e}")
        # Fall back or skip fundraising data
        return {"error": str(e)}
```

## API Costs Estimation

| API | Free Tier | Typical Cost |
|-----|-----------|--------------|
| Twitter/X | Limited | Free - $100/month |
| Crunchbase | Free (limited) | $500 - $2,000/month |
| Apollo.io | Free (limited) | $50 - $500/month |
| Hunter.io | Free (limited) | $99 - $500/month |

## Debugging Tips

### Check if API is configured
```bash
# Check .env file
cat .env | grep API
```

### Test API directly
```bash
# Test Twitter API
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "https://api.twitter.com/2/tweets/search/recent?query=test"

# Test Crunchbase API
curl -H "X-Apikey: YOUR_KEY" \
  "https://api.crunchbase.com/api/v4/entities/companies/search?name=test"
```

### View API logs
```bash
# In the backend terminal, look for:
# - Connection errors
# - Rate limit responses
# - Authentication failures
```

