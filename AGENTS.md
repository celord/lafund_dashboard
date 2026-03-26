# AGENTS.md

Guidelines for agentic coding agents operating in the LaFund Dashboard repository.

## Project Overview

LaFund Dashboard is a full-stack web application for tracking startup fundraises and monitoring social media engagement. It uses **React 18 + Tailwind CSS** frontend and **FastAPI + Python 3.11** backend with in-memory demo storage.

**Key Features:**
- Launch video tracking from X (Twitter) and LinkedIn
- Engagement metrics display (likes, views, retweets, comments)
- Fundraising data from Crunchbase integration
- Contact enrichment via Apollo.io
- AI-powered DM draft generation with Claude API
- Graceful fallback to demo/mock data when APIs unavailable

## Build, Lint, and Test Commands

### Frontend (React 18 + Tailwind CSS)

```bash
cd frontend

# Development server (http://localhost:3000)
npm start

# Production build
npm run build

# Run all tests
npm test

# Run single test file
npm test test_companies.js -- --testNamePattern="Company"

# Run tests matching pattern
npm test -- --testNamePattern="enrich"
```

### Backend (FastAPI + Python 3.11)

```bash
cd backend

# Development server (http://localhost:8000)
uvicorn main:app --reload

# Run all tests
pytest

# Run single test file
pytest test_companies.py

# Run single test function
pytest test_companies.py::test_get_companies

# Run tests matching pattern with verbose output
pytest -v -k "enrich"

# Code formatting (Black, line length 100)
black .

# Linting (Pylint, disable missing-docstring)
pylint . --disable=missing-docstring
```

### Combined

```bash
make run-backend      # Start FastAPI backend
make run-frontend     # Start React frontend  
make test             # Run backend tests
make clean            # Clean build artifacts
```

## Code Style Guidelines

### Both Languages

- **Line Length:** 100 characters (Black for Python, Prettier for JavaScript)
- **Indentation:** 2 spaces (frontend), 4 spaces (backend - Python standard)
- **File Encoding:** UTF-8
- **Trailing Commas:** Use consistently
- **End of Files:** Single newline

### Imports

#### Frontend (JavaScript/JSX)

```javascript
// Order: React/external, internal components, utilities, styles
import React from 'react';
import axios from 'axios';
import { BrowserRouter as Router } from 'react-router-dom';

import DashboardTable from './components/DashboardTable';
import { formatDate } from './utils/helpers';

import './App.css';
```

#### Backend (Python)

```python
# Order: stdlib, third-party, local
import os
from typing import List, Optional

import fastapi
from fastapi import FastAPI, HTTPException
from sqlalchemy import Column, String

from services.twitter import get_tweets
from schemas import CompanySchema
```

### Formatting

**Frontend:**
- Use Prettier automatically (configured in dev container)
- Run `npm start` enables format-on-save in VS Code
- Arrow functions for callbacks: `() => { ... }`
- JSX components in `.jsx` files

**Backend:**
- Run `black backend/` before committing
- PEP 8 compliant (enforced by Black)
- Type hints required (Pydantic models and function signatures)
- Docstrings for public functions (Pylint disables missing-docstring warnings)

### Type Annotations

**Backend (Python - Required):**
```python
def get_company(company_id: int) -> CompanySchema:
    """Retrieve a company by ID."""
    ...

async def fetch_twitter_data(handle: str) -> dict[str, Any]:
    """Async function to fetch Twitter data."""
    ...
```

**Frontend (JavaScript):**
- No TypeScript; use JSDoc for complex components
- Props validation via `PropTypes` when helpful

### Naming Conventions

**Backend (Python):**
- **Modules & files:** `snake_case` (e.g., `twitter.py`, `company_router.py`)
- **Classes:** `PascalCase` (e.g., `CompanySchema`, `TwitterService`)
- **Functions & variables:** `snake_case` (e.g., `get_companies()`, `api_key`)
- **Constants:** `UPPER_SNAKE_CASE` (e.g., `API_TIMEOUT`, `MAX_RETRIES`)
- **Private:** prefix with `_` (e.g., `_internal_helper()`)

**Frontend (JavaScript):**
- **Components:** `PascalCase` (e.g., `DashboardTable.jsx`, `AddCompanyForm.jsx`)
- **Functions & variables:** `camelCase` (e.g., `fetchCompanies()`, `isLoading`)
- **Constants:** `UPPER_SNAKE_CASE` (e.g., `API_BASE_URL`, `PAGE_SIZE`)
- **Private/internal:** prefix with `_` (e.g., `_formatDate()`)

### Error Handling

**Backend (FastAPI):**
```python
from fastapi import HTTPException

# Raise HTTP exceptions for API errors
if not company:
    raise HTTPException(status_code=404, detail="Company not found")

# Use try-except for external API calls (Twitter, Crunchbase, Apollo)
try:
    data = await get_twitter_data(handle)
except Exception as e:
    raise HTTPException(status_code=502, detail="Twitter API error")
```

**Frontend (React):**
```javascript
// Use try-catch with axios calls
try {
  const response = await axios.get('/api/companies');
  setCompanies(response.data);
} catch (error) {
  setError(error.response?.data?.detail || 'Failed to load companies');
}

// Show user-facing error messages
{error && <div className="text-red-600">{error}</div>}
```

### API Routes

**Backend Structure:**
- **Companies:** `/routers/companies.py` - CRUD operations
- **Enrichment:** `/routers/enrichment.py` - Contact enrichment (Apollo, Crunchbase)
- **Drafts:** `/routers/drafts.py` - DM draft generation (Twitter)
- **Services:** `/services/` - External API integrations (Twitter, Apollo, Crunchbase)

**Response Format:**
```json
{
  "data": {...},
  "status": "success"
}
```

## Development Environment

**Dev Container:** Python 3.11 + Node.js 18
**Ports:** 
- Backend: 8000 (FastAPI)
- Frontend: 3000 (React dev server)

**Environment Variables:** Copy `.env.example` to `.env`
- Required keys: `CRUNCHBASE_API_KEY`, `TWITTER_BEARER_TOKEN`, `APOLLO_API_KEY`, `CLAUDE_API_KEY`, `LINKEDIN_API_KEY`

## Key Files & Directories

```
frontend/
├── src/
│   ├── App.js                 # Main app component
│   ├── components/            # React components
│   ├── utils/                 # Helper functions
│   └── App.css / index.css    # Styling (Tailwind CSS)
├── package.json               # Dependencies & scripts
└── tailwind.config.js         # Tailwind config

backend/
├── main.py                    # FastAPI app entry
├── config.py                  # Configuration
├── schemas.py                 # Pydantic models
├── routers/                   # API route handlers
├── services/                  # External integrations
├── models/                    # Database models
└── requirements.txt           # Python dependencies
```

## Testing Notes

- **Frontend:** Jest via Create React App; no explicit test config file
- **Backend:** pytest with async support (pytest-asyncio); tests in separate files
- GitHub Actions runs both on PR and push to `main`/`develop`

## Before Committing

1. **Backend:** Run `black backend/ && pylint backend/ --disable=missing-docstring`
2. **Frontend:** Prettier auto-formats; ensure `npm run build` succeeds
3. **Tests:** Run `pytest backend/` and `npm test` (or specific test)
4. Verify no console errors; check `.eslintrc` in `package.json` for frontend rules
