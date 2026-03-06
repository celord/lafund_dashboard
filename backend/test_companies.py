"""Tests for routers/companies.py enhancements"""

import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from routers.companies import extract_tweet_id_from_url


def test_extract_tweet_id():
    """Test tweet ID extraction from URLs"""
    # Standard x.com URL
    url = "https://x.com/user/status/1234567890"
    assert extract_tweet_id_from_url(url) == "1234567890"

    # twitter.com URL
    url2 = "https://twitter.com/user/status/9876543210"
    assert extract_tweet_id_from_url(url2) == "9876543210"

    # Invalid URL should return None
    url3 = "https://x.com/user"
    assert extract_tweet_id_from_url(url3) is None


@pytest.mark.asyncio
async def test_add_launch_videos_invalid_company():
    """Test that add_launch_videos returns 404 for non-existent company"""
    from fastapi.testclient import TestClient
    from main import app

    client = TestClient(app)
    response = client.post(
        "/api/companies/99999/add-launch-videos?video_urls=https://x.com/test/status/123"
    )

    # Should return 404 since company doesn't exist
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_analyze_launch_video_x_url():
    """Test analyzing a launch video from X/Twitter"""
    from fastapi.testclient import TestClient
    from main import app

    client = TestClient(app)

    # First create a company
    create_response = client.post("/api/companies/?name=Test Company")
    assert create_response.status_code == 200

    # Then analyze a launch video
    video_url = "https://x.com/user/status/1234567890"
    analyze_response = client.post(
        f"/api/companies/launch-video/analyze?url={video_url}"
    )

    # Should return demo data since API not configured
    assert analyze_response.status_code == 200
    data = analyze_response.json()
    assert data["platform"] == "x"
    assert "metrics" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
