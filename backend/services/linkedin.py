"""
LinkedIn API integration service
Handles searching for launch announcements and engagement metrics
"""

import httpx
from typing import Dict, Optional
from config import settings
from datetime import datetime


class LinkedInAPIError(Exception):
    """Custom exception for LinkedIn API errors"""

    pass


async def search_company_posts(company_name: str) -> Dict:
    """
    Search for posts about a company on LinkedIn

    Args:
        company_name: Name of the company

    Returns:
        Dict with company posts and engagement metrics
    """
    if not settings.LINKEDIN_API_KEY:
        # Return mock data for demo when API is not configured
        return {
            "status": "demo_mode",
            "company": company_name,
            "message": "LinkedIn API not configured - showing demo data",
            "posts_found": 2,
            "posts": [
                {
                    "id": "linkedin_post_1",
                    "text": f"Excited to announce {company_name}'s Series A launch! 🚀",
                    "created_at": "2024-03-01T10:00:00Z",
                    "author": "demo_founder",
                    "likes": 450,
                    "comments": 78,
                    "shares": 120,
                    "views": 8900,
                    "url": "https://linkedin.com/feed/update/urn:li:post_123",
                    "has_video": True,
                },
                {
                    "id": "linkedin_post_2",
                    "text": f"Thrilled to share {company_name}'s journey - check out our launch video!",
                    "created_at": "2024-02-28T14:30:00Z",
                    "author": "demo_founder",
                    "likes": 320,
                    "comments": 54,
                    "shares": 89,
                    "views": 6200,
                    "url": "https://linkedin.com/feed/update/urn:li:post_124",
                    "has_video": True,
                },
            ],
        }

    headers = {
        "Authorization": f"Bearer {settings.LINKEDIN_API_KEY}",
        "User-Agent": "LaFund-Dashboard/1.0",
    }

    # Note: LinkedIn's Search API requires specific permissions and endpoints
    # This is a placeholder for the actual implementation
    try:
        async with httpx.AsyncClient() as client:
            # LinkedIn API endpoint for company posts
            response = await client.get(
                f"https://api.linkedin.com/v2/search?q={company_name}&queryString={company_name}",
                headers=headers,
                timeout=10.0,
            )

            if response.status_code != 200:
                raise LinkedInAPIError(
                    f"LinkedIn API error: {response.status_code} - {response.text}"
                )

            data = response.json()

            return {
                "status": "success",
                "company": company_name,
                "posts_found": len(data.get("elements", [])),
                "posts": data.get("elements", []),
            }

    except httpx.RequestError as e:
        raise LinkedInAPIError(f"Request error: {str(e)}")
    except Exception as e:
        raise LinkedInAPIError(f"Error searching LinkedIn: {str(e)}")


async def get_post_metrics(post_id: str) -> Dict:
    """
    Get detailed metrics for a specific LinkedIn post

    Args:
        post_id: The LinkedIn post ID

    Returns:
        Dict with post metrics
    """
    if not settings.LINKEDIN_API_KEY:
        # Return demo data
        return {
            "status": "demo_mode",
            "post_id": post_id,
            "message": "LinkedIn API not configured - showing demo data",
            "likes": 650,
            "comments": 120,
            "shares": 180,
            "views": 14500,
            "created_at": "2024-03-01T10:00:00Z",
            "last_updated": datetime.now().isoformat(),
        }

    headers = {"Authorization": f"Bearer {settings.LINKEDIN_API_KEY}"}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.linkedin.com/v2/posts/{post_id}",
                headers=headers,
                timeout=10.0,
            )

            if response.status_code != 200:
                raise LinkedInAPIError(
                    f"Failed to get post metrics: {response.status_code}"
                )

            post = response.json()

            return {
                "status": "success",
                "post_id": post_id,
                "likes": post.get("likeCount", 0),
                "comments": post.get("commentCount", 0),
                "shares": post.get("shareCount", 0),
                "views": post.get("viewCount", 0),
                "created_at": post.get("createdAt"),
                "last_updated": datetime.now().isoformat(),
            }

    except Exception as e:
        raise LinkedInAPIError(f"Error getting post metrics: {str(e)}")


async def search_fundraise_announcements(company_name: str) -> Dict:
    """
    Search for fundraise announcements about a company on LinkedIn

    Args:
        company_name: Name of the company

    Returns:
        Dict with fundraise announcements
    """
    if not settings.LINKEDIN_API_KEY:
        # Return mock data
        return {
            "status": "demo_mode",
            "company": company_name,
            "message": "LinkedIn API not configured - showing demo data",
            "announcements": 2,
            "posts": [
                {
                    "id": "fundraise_post_1",
                    "text": f"{company_name} raises $5M Series A",
                    "created_at": "2024-03-01T10:00:00Z",
                    "author": "demo_founder",
                    "likes": 890,
                    "comments": 145,
                    "shares": 340,
                },
                {
                    "id": "fundraise_post_2",
                    "text": f"Thrilled to announce {company_name}'s seed funding",
                    "created_at": "2024-01-15T09:00:00Z",
                    "author": "demo_founder",
                    "likes": 560,
                    "comments": 98,
                    "shares": 210,
                },
            ],
        }

    headers = {"Authorization": f"Bearer {settings.LINKEDIN_API_KEY}"}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.linkedin.com/v2/search",
                headers=headers,
                params={
                    "q": f"{company_name} fundraise",
                    "searchString": f"{company_name} raised OR {company_name} funding",
                },
                timeout=10.0,
            )

            if response.status_code != 200:
                raise LinkedInAPIError(f"Search failed: {response.status_code}")

            data = response.json()

            return {
                "status": "success",
                "company": company_name,
                "announcements": len(data.get("elements", [])),
                "posts": data.get("elements", []),
            }

    except Exception as e:
        raise LinkedInAPIError(f"Error searching announcements: {str(e)}")
