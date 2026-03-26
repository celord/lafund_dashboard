"""
X (Twitter) integration using Apify Tweet Scraper
Handles searching for launch videos and engagement metrics
"""

from datetime import datetime
from typing import Optional, Dict, List
from apify_client import ApifyClient
from config import settings


class TwitterAPIError(Exception):
    """Custom exception for Twitter API errors"""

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
        raise TwitterAPIError("APIFY_API_TOKEN not configured")
    return ApifyClient(settings.APIFY_API_TOKEN)


async def search_launch_videos(company_name: str, handle: Optional[str] = None) -> Dict:
    """
    Search for launch videos on X (Twitter) using Apify Tweet Scraper

    Args:
        company_name: Name of the company
        handle: Optional Twitter handle to search

    Returns:
        Dict with video tweets and engagement metrics
    """
    if not _is_apify_configured():
        # Return demo data when API not configured
        return {
            "status": "demo_mode",
            "company": company_name,
            "message": "Apify API not configured - showing demo data",
            "videos_found": 2,
            "tweets": [
                {
                    "id": "demo_tweet_1",
                    "text": f"Excited to announce {company_name}'s Series A launch! 🚀",
                    "created_at": "2024-03-01T10:00:00Z",
                    "author": "demo_user_1",
                    "author_verified": True,
                    "likes": 245,
                    "retweets": 89,
                    "replies": 23,
                    "views": 5400,
                    "url": "https://twitter.com/demo_user_1/status/demo_tweet_1",
                },
                {
                    "id": "demo_tweet_2",
                    "text": f"Check out {company_name}'s launch video - incredible product! 👏",
                    "created_at": "2024-03-02T14:30:00Z",
                    "author": "demo_user_2",
                    "author_verified": False,
                    "likes": 156,
                    "retweets": 45,
                    "replies": 12,
                    "views": 3200,
                    "url": "https://twitter.com/demo_user_2/status/demo_tweet_2",
                },
            ],
        }

    try:
        client = _get_apify_client()

        # Build search query
        search_term = handle if handle else company_name

        # Apify Tweet Scraper expects specific input format
        # Use searchTerms instead of queries for better compatibility
        run = client.actor("apidojo/tweet-scraper").call(
            run_input={
                "searchTerms": [search_term],  # Search for the company/handle name
                "maxTweetsPerSearch": 20,
                "language": "en",
            }
        )

        # Extract results
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        if not items:
            return {
                "status": "no_data",
                "company": company_name,
                "message": f"No tweets found for {company_name}",
                "videos_found": 0,
                "tweets": [],
            }

        # Format tweets - filter for ones with media/videos
        formatted_tweets = []
        for tweet in items:
            # Check if tweet has media (videos, images, etc)
            has_media = tweet.get("media") or tweet.get("video") or tweet.get("photos")

            # Extract metrics - handle various field name formats
            likes = tweet.get("likeCount") or tweet.get("likes") or 0
            retweets = tweet.get("retweetCount") or tweet.get("retweets") or 0
            replies = tweet.get("replyCount") or tweet.get("replies") or 0
            views = tweet.get("viewCount") or tweet.get("views") or 0

            # Ensure they're integers
            try:
                likes = int(likes) if likes else 0
                retweets = int(retweets) if retweets else 0
                replies = int(replies) if replies else 0
                views = int(views) if views else 0
            except (ValueError, TypeError):
                likes = retweets = replies = views = 0

            formatted_tweet = {
                "id": tweet.get("id", ""),
                "text": tweet.get("text", ""),
                "created_at": tweet.get("createdAt", ""),
                "author": tweet.get("author", {}).get("name", "")
                if isinstance(tweet.get("author"), dict)
                else tweet.get("author", ""),
                "author_verified": tweet.get("author", {}).get("isBlueVerified", False)
                if isinstance(tweet.get("author"), dict)
                else False,
                "likes": likes,
                "retweets": retweets,
                "replies": replies,
                "views": views,
                "url": tweet.get("url", ""),
                "has_media": has_media,
            }

            # Include all tweets (even without media) but prioritize ones with media
            formatted_tweets.append(formatted_tweet)

        # Sort by media first, then by engagement
        formatted_tweets.sort(
            key=lambda x: (not x["has_media"], -(x["views"] + x["likes"])),
            reverse=False,
        )

        return {
            "status": "success",
            "company": company_name,
            "videos_found": sum(1 for t in formatted_tweets if t["has_media"]),
            "tweets": formatted_tweets[:10],  # Return top 10
        }

    except Exception as e:
        # Graceful fallback
        return {
            "status": "error",
            "company": company_name,
            "message": f"Failed to search Twitter: {str(e)}",
            "error": str(e),
            "videos_found": 0,
            "tweets": [],
        }


async def get_engagement_metrics(tweet_id: str) -> Dict:
    """
    Get detailed engagement metrics for a specific tweet using Apify

    Args:
        tweet_id: The Twitter tweet ID

    Returns:
        Dict with engagement metrics
    """
    if not _is_apify_configured():
        # Return demo data when API not configured
        return {
            "status": "demo_mode",
            "tweet_id": tweet_id,
            "message": "Apify API not configured - showing demo data",
            "likes": 1250,
            "retweets": 445,
            "replies": 78,
            "views": 24500,
            "created_at": "2024-03-01T10:00:00Z",
            "last_updated": datetime.now().isoformat(),
        }

    try:
        client = _get_apify_client()

        # Use Apify Tweet Scraper to get single tweet
        run = client.actor("apidojo/tweet-scraper").call(
            run_input={
                "queries": [f"tweet_id:{tweet_id}"],
                "maxTweets": 1,
            }
        )

        # Extract results
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        if not items:
            return {
                "status": "not_found",
                "tweet_id": tweet_id,
                "message": f"Tweet {tweet_id} not found",
            }

        tweet = items[0]

        return {
            "status": "success",
            "tweet_id": tweet_id,
            "likes": tweet.get("likeCount", 0),
            "retweets": tweet.get("retweetCount", 0),
            "replies": tweet.get("replyCount", 0),
            "views": tweet.get("viewCount", 0),
            "created_at": tweet.get("createdAt"),
            "last_updated": datetime.now().isoformat(),
        }

    except Exception as e:
        return {
            "status": "error",
            "tweet_id": tweet_id,
            "message": f"Failed to get tweet metrics: {str(e)}",
            "error": str(e),
        }


async def search_company_mention(company_name: str, days_back: int = 7) -> Dict:
    """
    Search for recent mentions of a company (fundraise announcements) using Apify

    Args:
        company_name: Name of the company
        days_back: How many days back to search

    Returns:
        Dict with recent mentions
    """
    if not _is_apify_configured():
        # Return demo data when API not configured
        return {
            "status": "demo_mode",
            "company": company_name,
            "message": "Apify API not configured - showing demo data",
            "mentions": 3,
            "tweets": [
                {
                    "id": "mention_1",
                    "text": f"{company_name} raises Series A funding",
                    "created_at": "2024-03-01T10:00:00Z",
                },
                {
                    "id": "mention_2",
                    "text": f"Great news from {company_name} today!",
                    "created_at": "2024-02-28T15:30:00Z",
                },
                {
                    "id": "mention_3",
                    "text": f"{company_name} announces major partnership",
                    "created_at": "2024-02-27T09:15:00Z",
                },
            ],
        }

    try:
        client = _get_apify_client()

        # Search for fundraise mentions
        query = f'"{company_name}" (fundraise OR "funding round" OR "seed round" OR "Series A")'

        run = client.actor("apidojo/tweet-scraper").call(
            run_input={
                "queries": [query],
                "maxRequestsPerQuery": 1,
                "maxTweets": 10,
            }
        )

        # Extract results
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        return {
            "status": "success",
            "company": company_name,
            "mentions": len(items),
            "tweets": [
                {
                    "id": tweet.get("id", ""),
                    "text": tweet.get("text", ""),
                    "created_at": tweet.get("createdAt", ""),
                }
                for tweet in items
            ],
        }

    except Exception as e:
        return {
            "status": "error",
            "company": company_name,
            "message": f"Failed to search mentions: {str(e)}",
            "error": str(e),
            "mentions": 0,
            "tweets": [],
        }


async def get_tweet_by_id(tweet_id: str) -> Dict:
    """
    Get a specific tweet by ID using Apify

    Args:
        tweet_id: The tweet ID

    Returns:
        Dict with tweet data and metrics
    """
    if not _is_apify_configured():
        # Return demo data when API not configured
        return {
            "status": "demo_mode",
            "tweet_id": tweet_id,
            "message": "Apify API not configured - showing demo data",
            "id": tweet_id,
            "text": "Check out our amazing launch video! 🚀",
            "created_at": "2024-03-01T10:00:00Z",
            "author": "demo_user",
            "author_verified": True,
            "likes": 892,
            "retweets": 234,
            "replies": 45,
            "views": 12500,
            "url": f"https://x.com/demo_user/status/{tweet_id}",
        }

    try:
        client = _get_apify_client()

        # Use Apify to get the tweet
        run = client.actor("apidojo/tweet-scraper").call(
            run_input={
                "queries": [f"tweet_id:{tweet_id}"],
                "maxTweets": 1,
            }
        )

        # Extract results
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        if not items:
            return {
                "status": "not_found",
                "tweet_id": tweet_id,
                "message": f"Tweet {tweet_id} not found",
            }

        tweet = items[0]
        author = tweet.get("author", {})

        return {
            "status": "success",
            "id": tweet.get("id", tweet_id),
            "text": tweet.get("text", ""),
            "created_at": tweet.get("createdAt", ""),
            "author": author.get("name", ""),
            "author_verified": author.get("isBlueVerified", False),
            "likes": tweet.get("likeCount", 0),
            "retweets": tweet.get("retweetCount", 0),
            "replies": tweet.get("replyCount", 0),
            "views": tweet.get("viewCount", 0),
            "url": tweet.get("url", ""),
            "tweet_id": tweet_id,
        }

    except Exception as e:
        return {
            "status": "error",
            "tweet_id": tweet_id,
            "message": f"Failed to get tweet: {str(e)}",
            "error": str(e),
        }
