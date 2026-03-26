import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings from environment variables"""

    # API Keys
    CRUNCHBASE_API_KEY = os.getenv("CRUNCHBASE_API_KEY", "")
    TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")
    TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "")
    TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "")
    APOLLO_API_KEY = os.getenv("APOLLO_API_KEY", "")
    LINKEDIN_API_KEY = os.getenv("LINKEDIN_API_KEY", "")
    CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY", "")
    APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN", "")

    # Application
    DEBUG = os.getenv("DEBUG", "False") == "True"
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./lafund.db")

    # Cache
    CACHE_TTL = int(os.getenv("CACHE_TTL", "3600"))  # 1 hour in seconds


settings = Settings()
