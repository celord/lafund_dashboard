# LaFund Dashboard

A modern web application for tracking startup fundraises and monitoring launch engagement across social media platforms. Built with FastAPI, React, and designed for easy deployment via dev containers.

## Features

- **Fundraise Aggregation**: Pull funding announcements from Crunchbase (via official API)
- **Social Media Tracking**: Monitor engagement on X/Twitter and LinkedIn using Apify web scraping
- **Contact Enrichment**: Automatically enrich company data with founder/key contact information using Apify
- **Smart Outreach**: Generate personalized DM drafts for underperforming launches
- **Responsive Dashboard**: Modern UI for viewing all metrics in one place
- **Web Scraping**: Powered by Apify for reliable data extraction

## Tech Stack

- **Backend**: Python 3.11 + FastAPI
- **Frontend**: React 18 + Tailwind CSS
- **Deployment**: Docker + Dev Containers
- **Data Extraction**: Apify actors (Twitter, LinkedIn, Web Content)
- **Fundraising Data**: Crunchbase API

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
| `APIFY_API_TOKEN` | Apify API token (for Twitter, LinkedIn, lead gen) | Yes (for live data) |
| `CRUNCHBASE_API_KEY` | Crunchbase API key (for fundraising data) | No (demo data fallback) |
| `CLAUDE_API_KEY` | Claude API key (for AI draft generation) | No (demo fallback) |
| `CORS_ORIGINS` | Allowed CORS origins | No (defaults to localhost) |
| `DEBUG` | Enable debug mode | No |
| `DATABASE_URL` | Database connection URL | No (SQLite by default) |

### Getting API Keys

**Apify** (Required for live data):
1. Sign up at https://apify.com
2. Get your API token from Account Settings
3. Add to `.env`: `APIFY_API_TOKEN=your_token`

**Crunchbase** (Optional for fundraising data):
1. Sign up at https://crunchbase.com/api
2. Get your API key
3. Add to `.env`: `CRUNCHBASE_API_KEY=your_key`

**Claude** (Optional for AI drafts):
1. Sign up at https://anthropic.com
2. Get your API key
3. Add to `.env`: `CLAUDE_API_KEY=your_key`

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

### Using Apify for Web Scraping

This project uses **Apify actors** for all web scraping needs:

**Available Apify Integrations:**
- **Tweet Scraper** (`apidojo/tweet-scraper`) - Search tweets, engagement metrics
- **LinkedIn Profile Scraper** (`apimaestro/linkedin-posts-search-scraper-no-cookies`) - Extract posts and company data
- **Leads Finder** (`code_crafter/leads-finder`) - Find founder contacts and decision makers
- **Website Content Crawler** (`apify/website-content-crawler`) - Extract company website data

**How to use:**

1. Get an Apify API token: https://apify.com
2. Add to `.env`: `APIFY_API_TOKEN=your_token`
3. The backend will automatically use Apify actors for:
   - Twitter/X engagement tracking
   - LinkedIn profile and post scraping
   - Contact enrichment and lead finding

**Demo Mode:**
All integrations gracefully fall back to demo data when Apify token is not configured, so you can test the UI without API keys!

### Adding Crunchbase Integration (Optional)

1. Get API key from https://crunchbase.com/api
2. Add to `.env`: `CRUNCHBASE_API_KEY=your_key`
3. The backend will automatically use it in `/backend/services/crunchbase.py`

### Adding Claude Integration (Optional)

1. Get API key from https://anthropic.com
2. Add to `.env`: `CLAUDE_API_KEY=your_key`
3. The backend will use it for AI-powered DM draft generation in `/backend/routers/drafts.py`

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
