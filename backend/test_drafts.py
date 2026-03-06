"""Tests for DM draft generation"""

import pytest
from unittest.mock import patch, AsyncMock
from routers.drafts import generate_dm_with_claude, _generate_basic_dm


def test_generate_basic_dm_for_underperformers():
    """Test basic DM generation for low-performing launches"""
    performance = {
        "company_name": "TestCo",
        "product_name": "TestApp",
        "likes": 25,
        "views": 500,
        "amount_raised": 1000000,
    }

    message = _generate_basic_dm("TestCo", "@founder", performance)

    assert "TestCo" in message
    assert "@founder" in message
    assert "25" in message
    assert "500" in message
    assert "potential" in message  # Should include encouragement for low performance


def test_generate_basic_dm_for_high_performers():
    """Test basic DM generation for high-performing launches"""
    performance = {
        "company_name": "TestCo",
        "product_name": "TestApp",
        "likes": 500,
        "views": 15000,
        "amount_raised": 5000000,
    }

    message = _generate_basic_dm("TestCo", "@founder", performance)

    assert "TestCo" in message
    assert "@founder" in message
    assert "500" in message
    assert "15000" in message
    assert "Great launch momentum" in message


@pytest.mark.asyncio
async def test_generate_dm_with_claude_fallback():
    """Test that generate_dm_with_claude falls back to basic generation when API not configured"""
    performance = {
        "company_name": "TestCo",
        "product_name": "TestApp",
        "likes": 50,
        "views": 1000,
        "amount_raised": 2000000,
    }

    message = await generate_dm_with_claude("TestCo", "@founder", performance)

    # Should fall back to basic generation
    assert isinstance(message, str)
    assert len(message) > 0
    assert "@founder" in message


def test_performance_metrics_structure():
    """Test that performance context has required metrics"""
    performance = {
        "company_name": "Test",
        "product_name": "Product",
        "likes": 100,
        "views": 5000,
        "amount_raised": 3000000,
    }

    required_fields = ["company_name", "likes", "views", "amount_raised"]
    for field in required_fields:
        assert field in performance, f"Missing field: {field}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
