# Dev Container Setup Guide

This project uses VS Code Dev Containers to provide a consistent development environment. Here's how to get started.

## Prerequisites

1. **Docker** - Download from [docker.com](https://www.docker.com/products/docker-desktop)
2. **VS Code** - Download from [code.visualstudio.com](https://code.visualstudio.com)
3. **Dev Containers Extension** - Install from VS Code marketplace (search "Dev Containers")

## Quick Start (5 minutes)

### Step 1: Clone and Open in Container

```bash
# Clone the repository
git clone <your-repo-url>
cd lafund_dashboard

# Open in VS Code
code .
```

In VS Code:
- Click the green icon in the bottom-left corner
- Select "Reopen in Container"
- Wait for the container to build (2-3 minutes first time)

### Step 2: Set Environment Variables

```bash
# In the terminal inside the container:
cp .env.example .env

# Edit .env and add your API keys (optional for demo mode)
```

### Step 3: Run Both Services

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm install  # Only needed once
npm start
```

Now visit:
- Frontend: http://localhost:3000
- Backend API Docs: http://localhost:8000/docs
- Backend Redoc: http://localhost:8000/redoc

## What Dev Containers Do

- **Isolated Environment**: Everything runs in Docker, no conflicts with your system
- **Consistent Setup**: Same Python/Node versions for everyone
- **Auto-Install**: Dependencies install automatically on container creation
- **Port Forwarding**: Backend (8000) and Frontend (3000) auto-forward
- **VS Code Integration**: Full IDE features inside the container

## Environment Variables

Create a `.env` file (copy from `.env.example`):

```bash
# Twitter API (optional for demo mode)
TWITTER_BEARER_TOKEN=your_token_here

# Crunchbase API (optional for demo mode)
CRUNCHBASE_API_KEY=your_key_here

# Apollo.io API (optional for demo mode)
APOLLO_API_KEY=your_key_here

# Other settings
DEBUG=False
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

## Useful Commands

### Backend
```bash
cd backend

# Run development server with auto-reload
uvicorn main:app --reload

# Run tests
pytest

# Format code
black .

# Lint
pylint **/*.py
```

### Frontend
```bash
cd frontend

# Start dev server with hot reload
npm start

# Build for production
npm run build

# Run tests
npm test
```

## Troubleshooting

### Container won't start
```bash
# Rebuild the container
Ctrl+Shift+P → Dev Containers: Rebuild Container
```

### Port already in use
```bash
# Change port in Makefile or uvicorn/npm start command
# Backend: uvicorn main:app --reload --port 8001
# Frontend: PORT=3001 npm start
```

### Dependencies not installing
```bash
# Manually install inside container
cd backend && pip install -r requirements.txt
cd frontend && npm ci
```

### Clear everything and start fresh
```bash
# Remove container and image
docker system prune -a
# Then: Ctrl+Shift+P → Dev Containers: Rebuild Container
```

## Next Steps

1. Add your API keys to `.env`
2. Run the enrichment functions to pull real data
3. Build out additional features based on the roadmap in README.md

## Learning Resources

- [Dev Containers Documentation](https://code.visualstudio.com/docs/devcontainers/containers)
- [Docker Getting Started](https://docs.docker.com/get-started/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev)

