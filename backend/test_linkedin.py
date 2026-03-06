"""Tests for LinkedIn service"""

import pytest
from services.linkedin import (
    search_company_posts,
    get_post_metrics,
    search_fundraise_announcements,
)


@pytest.mark.asyncio
async def test_search_company_posts_demo_mode():
    """Test that search_company_posts returns demo data when API not configured"""
    result = await search_company_posts("TechStartup")

    assert result["status"] == "demo_mode"
    assert result["company"] == "TechStartup"
    assert "posts_found" in result
    assert "posts" in result


@pytest.mark.asyncio
async def test_get_post_metrics_demo_mode():
    """Test that get_post_metrics returns demo data when API not configured"""
    result = await get_post_metrics("linkedin_post_123")

    assert result["status"] == "demo_mode"
    assert result["post_id"] == "linkedin_post_123"
    assert "likes" in result
    assert "comments" in result
    assert "shares" in result
    assert "views" in result


@pytest.mark.asyncio
async def test_search_fundraise_announcements_demo_mode():
    """Test that search_fundraise_announcements returns demo data when API not configured"""
    result = await search_fundraise_announcements("TechStartup")

    assert result["status"] == "demo_mode"
    assert result["company"] == "TechStartup"
    assert "announcements" in result
    assert "posts" in result


@pytest.mark.asyncio
async def test_post_metrics_structure():
    """Test that post metrics have required fields"""
    result = await get_post_metrics("test_post")

    required_fields = ["status", "post_id", "likes", "comments", "shares", "views"]
    for field in required_fields:
        assert field in result, f"Missing field: {field}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
