"""
LinkedIn integration using Apify Profile Scraper
Handles searching for company profiles and engagement metrics
"""

from typing import Dict, Optional
from apify_client import ApifyClient
from config import settings
from datetime import datetime


class LinkedInAPIError(Exception):
    """Custom exception for LinkedIn API errors"""

    pass


def _is_apify_configured() -> bool:
    """Check if Apify API token is properly configured"""
    return bool(
        settings.APIFY_API_TOKEN
        and settings.APIFY_API_TOKEN != "your_apify_api_token_here"
        and settings.APIFY_API_TOKEN != ""
    )


def _get_apify_client() -> ApifyClient:
    """Initialize Apify client with API token"""
    if not _is_apify_configured():
        raise LinkedInAPIError("APIFY_API_TOKEN not configured")
    return ApifyClient(settings.APIFY_API_TOKEN)


async def search_company_posts(company_name: str) -> Dict:
    """
    Search for posts about a company on LinkedIn using Apify

    Args:
        company_name: Name of the company

    Returns:
        Dict with company posts and engagement metrics
    """
    if not _is_apify_configured():
        # Return demo data for demo mode
        return {
            "status": "demo_mode",
            "company": company_name,
            "message": "Apify API not configured - showing demo data",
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

    try:
        client = _get_apify_client()

        # Use Apify LinkedIn Profile Posts scraper
        run = client.actor("apimaestro/linkedin-posts-search-scraper-no-cookies").call(
            run_input={
                "searchKeyword": company_name,
                "maxRequests": 5,
            }
        )

        # Extract results
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        if not items:
            return {
                "status": "no_data",
                "company": company_name,
                "message": f"No posts found for {company_name}",
                "posts_found": 0,
                "posts": [],
            }

        # Format posts
        posts = []
        for post in items[:10]:
            posts.append(
                {
                    "id": post.get("postId", ""),
                    "text": post.get("text", ""),
                    "created_at": post.get("createdAt", ""),
                    "author": post.get("author", {}).get("name", ""),
                    "likes": post.get("likeCount", 0),
                    "comments": post.get("commentCount", 0),
                    "shares": post.get("shareCount", 0),
                    "views": post.get("impressionCount", 0),
                    "url": post.get("postUrl", ""),
                    "has_video": "video" in (post.get("type", "") or "").lower(),
                }
            )

        return {
            "status": "success",
            "company": company_name,
            "posts_found": len(posts),
            "posts": posts,
        }

    except Exception as e:
        # Graceful fallback
        return {
            "status": "error",
            "company": company_name,
            "message": f"Failed to search LinkedIn posts: {str(e)}",
            "error": str(e),
            "posts_found": 0,
            "posts": [],
        }


async def get_post_metrics(post_id: str) -> Dict:
    """
    Get detailed metrics for a LinkedIn post using Apify

    Args:
        post_id: The LinkedIn post ID

    Returns:
        Dict with post metrics
    """
    if not _is_apify_configured():
        # Return demo data
        return {
            "status": "demo_mode",
            "post_id": post_id,
            "message": "Apify API not configured - showing demo data",
            "likes": 650,
            "comments": 120,
            "shares": 180,
            "views": 14500,
            "created_at": "2024-03-01T10:00:00Z",
            "last_updated": datetime.now().isoformat(),
        }

    try:
        client = _get_apify_client()

        # Use Apify to search for the specific post
        run = client.actor("apimaestro/linkedin-posts-search-scraper-no-cookies").call(
            run_input={
                "searchKeyword": post_id,
                "maxRequests": 1,
            }
        )

        # Extract results
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        if not items:
            return {
                "status": "not_found",
                "post_id": post_id,
                "message": f"Post {post_id} not found",
            }

        post = items[0]

        return {
            "status": "success",
            "post_id": post_id,
            "likes": post.get("likeCount", 0),
            "comments": post.get("commentCount", 0),
            "shares": post.get("shareCount", 0),
            "views": post.get("impressionCount", 0),
            "created_at": post.get("createdAt"),
            "last_updated": datetime.now().isoformat(),
        }

    except Exception as e:
        return {
            "status": "error",
            "post_id": post_id,
            "message": f"Error getting post metrics: {str(e)}",
            "error": str(e),
        }


async def search_fundraise_announcements(company_name: str) -> Dict:
    """
    Search for fundraise announcements about a company on LinkedIn using Apify

    Args:
        company_name: Name of the company

    Returns:
        Dict with fundraise announcements
    """
    if not _is_apify_configured():
        # Return demo data
        return {
            "status": "demo_mode",
            "company": company_name,
            "message": "Apify API not configured - showing demo data",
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

    try:
        client = _get_apify_client()

        # Search for fundraise announcements
        search_term = f"{company_name} fundraise OR {company_name} funding OR {company_name} Series"

        run = client.actor("apimaestro/linkedin-posts-search-scraper-no-cookies").call(
            run_input={
                "searchKeyword": search_term,
                "maxRequests": 5,
            }
        )

        # Extract results
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        # Format posts
        posts = []
        for post in items[:10]:
            posts.append(
                {
                    "id": post.get("postId", ""),
                    "text": post.get("text", ""),
                    "created_at": post.get("createdAt", ""),
                    "author": post.get("author", {}).get("name", ""),
                    "likes": post.get("likeCount", 0),
                    "comments": post.get("commentCount", 0),
                    "shares": post.get("shareCount", 0),
                }
            )

        return {
            "status": "success",
            "company": company_name,
            "announcements": len(posts),
            "posts": posts,
        }

    except Exception as e:
        return {
            "status": "error",
            "company": company_name,
            "message": f"Error searching announcements: {str(e)}",
            "error": str(e),
            "announcements": 0,
            "posts": [],
        }
