# LaFund Dashboard

A modern web application for tracking startup fundraises and monitoring launch engagement across social media platforms. Built with FastAPI, React, and designed for easy deployment via dev containers.

## Features

- **Fundraise Aggregation**: Pull funding announcements from Crunchbase, Y Combinator, and other sources
- **Social Media Tracking**: Monitor engagement (likes, views, comments) on X/Twitter and LinkedIn
- **Contact Enrichment**: Automatically enrich company data with founder/key contact information
- **Smart Outreach**: Generate personalized DM drafts for underperforming launches
- **Responsive Dashboard**: Modern UI for viewing all metrics in one place

## Tech Stack

- **Backend**: Python 3.11 + FastAPI
- **Frontend**: React 18 + Tailwind CSS
- **Deployment**: Docker + Dev Containers
- **APIs**: X API, LinkedIn API, Crunchbase API, Apollo.io

## Quick Start with Dev Containers

### Prerequisites

- Docker installed
- VS Code with Dev Containers extension
- (Optional) API keys for data sources

### Setup

1. **Open in Dev Container**
   - Clone the repository
   - Open in VS Code
   - Click "Reopen in Container" when prompted
   - Wait for setup to complete (dependencies will auto-install)

2. **Set Up Environment Variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Start Backend** (in VS Code terminal)
   ```bash
   cd backend
   uvicorn main:app --reload
   # Backend runs on http://localhost:8000
   ```

4. **Start Frontend** (in another VS Code terminal)
   ```bash
   cd frontend
   npm install  # if not already done
   npm start
   # Frontend runs on http://localhost:3000
   ```

## Project Structure

```
lafund_dashboard/
├── .devcontainer/
│   ├── devcontainer.json      # Dev container config
│   └── post-create.sh         # Setup script
├── backend/
│   ├── main.py                # FastAPI app entry point
│   ├── config.py              # Configuration management
│   ├── schemas.py             # Pydantic models
│   ├── routers/
│   │   ├── companies.py       # Company management endpoints
│   │   ├── enrichment.py      # Contact enrichment endpoints
│   │   └── drafts.py          # DM draft generation endpoints
│   ├── services/              # External API integrations
│   ├── models/                # Database models
│   └── requirements.txt        # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AddCompanyForm.jsx
│   │   │   └── DashboardTable.jsx
│   │   ├── App.js
│   │   └── index.js
│   ├── public/
│   ├── package.json
│   └── tailwind.config.js
├── .env.example               # Environment variables template
├── Makefile                   # Useful commands
└── README.md
```

## API Endpoints

### Companies
- `GET /api/companies/` - List all companies
- `POST /api/companies/` - Add a new company
- `GET /api/companies/{id}` - Get company details
- `GET /api/companies/search/{query}` - Search companies

### Enrichment
- `POST /api/enrichment/enrich/{company_id}` - Enrich with contact info
- `GET /api/enrichment/apollo-lookup` - Search Apollo.io
- `GET /api/enrichment/hunter-lookup` - Search Hunter.io

### Drafts
- `POST /api/drafts/generate` - Generate DM draft
- `GET /api/drafts/history/{company_id}` - View draft history

### Health
- `GET /health` - API health check
- `GET /` - API info

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `CRUNCHBASE_API_KEY` | Crunchbase API key | No |
| `TWITTER_BEARER_TOKEN` | Twitter API v2 bearer token | No |
| `APOLLO_API_KEY` | Apollo.io API key | No |
| `CORS_ORIGINS` | Allowed CORS origins | No (defaults to localhost) |
| `DEBUG` | Enable debug mode | No |
| `DATABASE_URL` | Database connection URL | No (SQLite by default) |

## Development

### Backend Development

```bash
cd backend

# Run with auto-reload
uvicorn main:app --reload

# Run tests
pytest

# Format code
black .

# Lint
pylint **/*.py
```

### Frontend Development

```bash
cd frontend

# Start dev server with hot reload
npm start

# Build for production
npm run build

# Run tests
npm test
```

## Integration Guide

### Adding Crunchbase Integration

1. Get API key from https://crunchbase.com/api
2. Add to `.env`: `CRUNCHBASE_API_KEY=your_key`
3. In `backend/services/`, create `crunchbase.py`:

```python
import httpx
from config import settings

async def search_fundraise(company_name: str):
    headers = {"X-API-Token": settings.CRUNCHBASE_API_KEY}
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://api.crunchbase.com/...",
            headers=headers,
            params={"name": company_name}
        )
    return response.json()
```

### Adding X API Integration

1. Get API credentials from https://developer.twitter.com
2. Add to `.env`: `TWITTER_BEARER_TOKEN=your_token`
3. In `backend/services/`, create `twitter.py`:

```python
import tweepy
from config import settings

client = tweepy.Client(bearer_token=settings.TWITTER_BEARER_TOKEN)

async def search_launch_videos(company_name: str):
    query = f"{company_name} launch video -is:retweet"
    tweets = client.search_recent_tweets(query=query, max_results=10)
    return tweets.data
```

### Adding Contact Enrichment

1. Get API key from https://apollo.io
2. Add to `.env`: `APOLLO_API_KEY=your_key`
3. In `backend/routers/enrichment.py`, integrate Apollo lookup

## Deployment

### Docker Deployment

```bash
# Build image
docker build -t lafund-dashboard .

# Run container
docker run -p 8000:8000 -p 3000:3000 --env-file .env lafund-dashboard
```

### Production Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Use environment-specific database (PostgreSQL recommended)
- [ ] Configure Redis for caching
- [ ] Set up proper CORS origins
- [ ] Use HTTPS in production
- [ ] Add API rate limiting
- [ ] Set up logging and monitoring
- [ ] Configure database backups

## Contributing

1. Create a feature branch
2. Make changes
3. Write tests
4. Submit pull request

## License

MIT

## Support

For issues or questions, open an issue on GitHub or check the docs at `/docs` when running the backend.

## Roadmap

- [ ] Database persistence (SQLite → PostgreSQL)
- [ ] Advanced analytics and trending
- [ ] Scheduled data sync jobs
- [ ] Email notifications for new launches
- [ ] API rate limiting and throttling
- [ ] User authentication and multi-user support
- [ ] Export data to CSV/PDF
- [ ] Integration with more data sources
- [ ] ML-based engagement prediction
