# Contributing to LaFund Dashboard

Thank you for your interest in contributing! This document provides guidelines and setup instructions.

## Development Setup

### Prerequisites
- Docker & Docker Compose
- VS Code with Dev Containers extension
- Git

### Quick Start

```bash
# Clone and open in dev container
git clone <repo>
cd lafund_dashboard
code .
# Reopen in Container when prompted
```

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
# or for bugfixes
git checkout -b fix/bug-description
```

### 2. Make Your Changes

#### Backend Changes
```bash
cd backend

# Format your code
black .

# Lint your code
pylint **/*.py

# Run tests
pytest

# Check type hints (optional)
mypy .
```

#### Frontend Changes
```bash
cd frontend

# Install dependencies
npm install

# Run with hot reload
npm start

# Format with Prettier
npm run format

# Run tests
npm test
```

### 3. Commit Changes

```bash
# Use clear, descriptive commit messages
git commit -m "feat: add social metrics enrichment for companies

- Integrate Twitter API search for launch videos
- Add engagement metrics tracking (likes, views, retweets)
- Include error handling and rate limiting
- Update company model to store metrics"

# Or for bugfixes
git commit -m "fix: handle missing API keys gracefully

- Return demo data when API keys not configured
- Add helpful error messages to users
- Update docs with API key setup guide"
```

**Commit Message Format:**
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation
- `style:` - Code style (formatting, etc.)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Build/dependency updates

### 4. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
# Then create a PR on GitHub
```

## Code Standards

### Python (Backend)

- **Style Guide**: PEP 8 (enforced by Black)
- **Line Length**: 100 characters
- **Imports**: Use `isort` for organizing imports
- **Type Hints**: Required for function parameters and returns

```python
# Good
from typing import Optional, Dict
from services import twitter

async def search_company(name: str, limit: int = 10) -> Dict:
    """Search for company on Twitter.
    
    Args:
        name: Company name to search for
        limit: Maximum results to return
        
    Returns:
        Dict with search results
    """
    results = await twitter.search_launch_videos(name)
    return results

# Bad
def search(name, limit=10):
    result = twitter.search(name)
    return result
```

### JavaScript/React (Frontend)

- **Style Guide**: Airbnb style guide
- **Formatting**: Prettier (auto-format on save)
- **Naming**: camelCase for variables, PascalCase for components
- **Functional Components**: Prefer hooks over class components

```jsx
// Good
function CompanyCard({ company, onEnrich }) {
  const [loading, setLoading] = useState(false);
  
  const handleEnrich = useCallback(async () => {
    setLoading(true);
    try {
      await enrichCompany(company.id);
    } finally {
      setLoading(false);
    }
  }, [company.id]);
  
  return (
    <div className="company-card">
      <h3>{company.name}</h3>
      <button onClick={handleEnrich} disabled={loading}>
        {loading ? 'Enriching...' : 'Enrich'}
      </button>
    </div>
  );
}

// Bad
class CompanyCard extends React.Component {
  enrich() {
    this.setState({loading: true});
    enrichCompany(this.props.company.id)
      .then(() => this.setState({loading: false}));
  }
  render() { ... }
}
```

## Testing

### Backend Tests
```bash
cd backend

# Run all tests
pytest

# Run specific test file
pytest tests/test_twitter.py

# Run with coverage
pytest --cov=.

# Watch mode
pytest-watch
```

### Frontend Tests
```bash
cd frontend

# Run tests
npm test

# Watch mode
npm test -- --watch

# Coverage
npm test -- --coverage
```

### Test File Structure
```python
# backend/tests/test_twitter.py
import pytest
from services import twitter

@pytest.mark.asyncio
async def test_search_launch_videos():
    """Test searching for launch videos."""
    result = await twitter.search_launch_videos("TestCorp")
    assert result["status"] == "success"
    assert "videos_found" in result

@pytest.mark.asyncio
async def test_search_launch_videos_not_found():
    """Test when no videos are found."""
    result = await twitter.search_launch_videos("NonexistentCorp12345")
    assert result["status"] == "not_found"
```

## Pull Request Guidelines

### Before Submitting
- [ ] Tests pass (`pytest` and `npm test`)
- [ ] Code is formatted (`black .` and `prettier`)
- [ ] Linting passes (`pylint` and `eslint`)
- [ ] No new warnings in the console
- [ ] Documentation is updated
- [ ] Branch is up to date with `main`

### PR Description Template
```markdown
## Description
Brief description of the changes

## Type of Change
- [ ] New feature
- [ ] Bug fix
- [ ] Documentation update
- [ ] Performance improvement

## Related Issues
Fixes #123
Related to #456

## Testing
Describe how you tested the changes:
- [ ] Tested locally
- [ ] Added/updated unit tests
- [ ] Added/updated integration tests

## Screenshots (if applicable)
[Add screenshots for UI changes]

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review of own code completed
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tests added/updated
```

## Common Tasks

### Adding a New API Integration

1. Create `backend/services/new_api.py`:
```python
"""New API service integration"""
from config import settings

class NewAPIError(Exception):
    pass

async def search_data(query: str):
    """Search the API."""
    if not settings.NEW_API_KEY:
        return {"status": "demo_mode"}
    
    # Implementation here
    pass
```

2. Add router in `backend/routers/new_route.py`
3. Import in `backend/services/__init__.py`
4. Update `main.py` to include router
5. Add tests in `backend/tests/test_new_api.py`
6. Document in `API_SETUP.md`

### Adding a New Frontend Component

1. Create `frontend/src/components/NewComponent.jsx`
2. Write component with hooks
3. Add propTypes or TypeScript
4. Create test file `frontend/src/components/NewComponent.test.jsx`
5. Import and use in appropriate page/component

## Database Migrations

When updating the data model:

```bash
# Create a migration (when database is set up)
alembic revision --autogenerate -m "add new field to companies"

# Apply migrations
alembic upgrade head
```

## Performance Tips

### Backend
- Use async/await for I/O operations
- Implement caching for frequently accessed data
- Use connection pooling for databases
- Monitor API rate limits

### Frontend
- Use React.memo for expensive components
- Implement pagination for large lists
- Lazy load images
- Use production build for testing

## Debugging

### Backend Debug Mode
```bash
# Run with debug flag
DEBUG=True uvicorn main:app --reload

# Use Python debugger
import pdb; pdb.set_trace()
```

### Frontend Debug Mode
```bash
# Use React DevTools browser extension
# Chrome DevTools Console for errors
# VS Code debugger (configured in .vscode/launch.json)
```

## Security Guidelines

- Never commit `.env` files (use `.env.example`)
- Don't store secrets in code
- Validate all API inputs
- Use HTTPS in production
- Keep dependencies updated
- Run security scans regularly

## Questions?

- Check existing issues and discussions
- Read API documentation in `API_SETUP.md`
- Review similar implemented features
- Ask in pull request reviews

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Assume good intentions
- Help others grow

Thank you for contributing! 🎉
