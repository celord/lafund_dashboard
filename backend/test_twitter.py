"""Tests for Twitter service enhancements"""

import pytest
from unittest.mock import patch, AsyncMock
from services.twitter import get_tweet_by_id
from routers.companies import extract_tweet_id_from_url


@pytest.mark.asyncio
async def test_get_tweet_by_id_demo_mode():
    """Test get_tweet_by_id returns demo data when API not configured"""
    result = await get_tweet_by_id("123456789")

    assert result["status"] == "demo_mode"
    assert result["tweet_id"] == "123456789"
    assert "likes" in result
    assert "views" in result
    assert "author" in result


def test_extract_tweet_id_from_url():
    """Test extraction of tweet ID from various X/Twitter URL formats"""
    # Test x.com format
    url1 = "https://x.com/user/status/1234567890"
    assert extract_tweet_id_from_url(url1) == "1234567890"

    # Test twitter.com format
    url2 = "https://twitter.com/user/status/9876543210"
    assert extract_tweet_id_from_url(url2) == "9876543210"

    # Test invalid format
    url3 = "https://x.com/user/profile"
    assert extract_tweet_id_from_url(url3) is None


@pytest.mark.asyncio
async def test_get_tweet_by_id_metrics_returned():
    """Test that get_tweet_by_id returns properly formatted metrics"""
    result = await get_tweet_by_id("123456789")

    required_fields = [
        "status",
        "tweet_id",
        "author",
        "likes",
        "views",
        "retweets",
        "replies",
    ]
    for field in required_fields:
        assert field in result, f"Missing field: {field}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
