"""
X (Twitter) API integration service
Handles searching for launch videos and engagement metrics
"""

import httpx
import asyncio
from datetime import datetime
from typing import Optional, Dict, List
from config import settings


class TwitterAPIError(Exception):
    """Custom exception for Twitter API errors"""

    pass


async def search_launch_videos(company_name: str, handle: Optional[str] = None) -> Dict:
    """
    Search for launch videos on X (Twitter) for a company

    Args:
        company_name: Name of the company
        handle: Optional Twitter handle to search

    Returns:
        Dict with video tweets and engagement metrics
    """
    if not settings.TWITTER_BEARER_TOKEN:
        # Return mock data for demo when API is not configured
        return {
            "status": "demo_mode",
            "company": company_name,
            "message": "Twitter API not configured - showing demo data",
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

    headers = {
        "Authorization": f"Bearer {settings.TWITTER_BEARER_TOKEN}",
        "User-Agent": "LaFund-Dashboard/1.0",
    }

    # Search query for launch videos
    query = f'"{company_name}" (launch OR announcement) has:videos -is:retweet'

    params = {
        "query": query,
        "max_results": 10,
        "tweet.fields": "public_metrics,created_at,author_id",
        "expansions": "author_id",
        "user.fields": "username,verified",
        "media.fields": "url",
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.twitter.com/2/tweets/search/recent",
                headers=headers,
                params=params,
                timeout=10.0,
            )

            if response.status_code != 200:
                raise TwitterAPIError(
                    f"Twitter API error: {response.status_code} - {response.text}"
                )

            data = response.json()

            # Format response
            tweets = data.get("data", [])
            includes = data.get("includes", {})
            users = {u["id"]: u for u in includes.get("users", [])}

            formatted_tweets = []
            for tweet in tweets:
                author = users.get(tweet.get("author_id"), {})
                metrics = tweet.get("public_metrics", {})

                formatted_tweets.append(
                    {
                        "id": tweet["id"],
                        "text": tweet["text"],
                        "created_at": tweet.get("created_at"),
                        "author": author.get("username"),
                        "author_verified": author.get("verified"),
                        "likes": metrics.get("like_count", 0),
                        "retweets": metrics.get("retweet_count", 0),
                        "replies": metrics.get("reply_count", 0),
                        "views": metrics.get("impression_count", 0),
                        "url": f"https://twitter.com/{author.get('username')}/status/{tweet['id']}",
                    }
                )

            return {
                "status": "success",
                "company": company_name,
                "videos_found": len(formatted_tweets),
                "tweets": formatted_tweets,
            }

    except asyncio.TimeoutError:
        raise TwitterAPIError("Twitter API request timed out")
    except httpx.RequestError as e:
        raise TwitterAPIError(f"Request error: {str(e)}")


async def get_engagement_metrics(tweet_id: str) -> Dict:
    """
    Get detailed engagement metrics for a specific tweet

    Args:
        tweet_id: The Twitter tweet ID

    Returns:
        Dict with engagement metrics
    """
    if not settings.TWITTER_BEARER_TOKEN:
        # Return demo data when API is not configured
        return {
            "status": "demo_mode",
            "tweet_id": tweet_id,
            "message": "Twitter API not configured - showing demo data",
            "likes": 1250,
            "retweets": 445,
            "replies": 78,
            "views": 24500,
            "created_at": "2024-03-01T10:00:00Z",
            "last_updated": datetime.now().isoformat(),
        }

    headers = {"Authorization": f"Bearer {settings.TWITTER_BEARER_TOKEN}"}

    params = {"tweet.fields": "public_metrics,created_at"}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.twitter.com/2/tweets/{tweet_id}",
                headers=headers,
                params=params,
                timeout=10.0,
            )

            if response.status_code != 200:
                raise TwitterAPIError(
                    f"Failed to get tweet metrics: {response.status_code}"
                )

            tweet = response.json()["data"]
            metrics = tweet.get("public_metrics", {})

            return {
                "status": "success",
                "tweet_id": tweet_id,
                "likes": metrics.get("like_count", 0),
                "retweets": metrics.get("retweet_count", 0),
                "replies": metrics.get("reply_count", 0),
                "views": metrics.get("impression_count", 0),
                "created_at": tweet.get("created_at"),
                "last_updated": datetime.now().isoformat(),
            }

    except Exception as e:
        raise TwitterAPIError(f"Error getting engagement metrics: {str(e)}")


async def search_company_mention(company_name: str, days_back: int = 7) -> Dict:
    """
    Search for recent mentions of a company (fundraise announcements)

    Args:
        company_name: Name of the company
        days_back: How many days back to search

    Returns:
        Dict with recent mentions
    """
    if not settings.TWITTER_BEARER_TOKEN:
        # Return demo data when API is not configured
        return {
            "status": "demo_mode",
            "company": company_name,
            "message": "Twitter API not configured - showing demo data",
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

    headers = {"Authorization": f"Bearer {settings.TWITTER_BEARER_TOKEN}"}

    # Search for fundraise/announcement mentions
    query = f'"{company_name}" (fundraise OR "funding round" OR "seed round" OR "Series A") -is:retweet'

    params = {
        "query": query,
        "max_results": 10,
        "tweet.fields": "public_metrics,created_at",
        "sort_order": "recency",
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.twitter.com/2/tweets/search/recent",
                headers=headers,
                params=params,
                timeout=10.0,
            )

            if response.status_code != 200:
                raise TwitterAPIError(f"Search failed: {response.status_code}")

            tweets = response.json().get("data", [])

            return {
                "status": "success",
                "company": company_name,
                "mentions": len(tweets),
                "tweets": tweets,
            }

    except Exception as e:
        raise TwitterAPIError(f"Error searching mentions: {str(e)}")


async def get_tweet_by_id(tweet_id: str) -> Dict:
    """
    Get a specific tweet by ID from X/Twitter

    Args:
        tweet_id: The tweet ID (from URL like x.com/user/status/TWEET_ID)

    Returns:
        Dict with tweet data and metrics
    """
    if not settings.TWITTER_BEARER_TOKEN:
        # Return mock data for demo
        return {
            "status": "demo_mode",
            "tweet_id": tweet_id,
            "message": "Twitter API not configured - showing demo data",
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

    headers = {
        "Authorization": f"Bearer {settings.TWITTER_BEARER_TOKEN}",
        "User-Agent": "LaFund-Dashboard/1.0",
    }

    params = {
        "tweet.fields": "public_metrics,created_at,author_id",
        "expansions": "author_id",
        "user.fields": "username,verified",
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.twitter.com/2/tweets/{tweet_id}",
                headers=headers,
                params=params,
                timeout=10.0,
            )

            if response.status_code != 200:
                # Return demo data if tweet not found
                return {
                    "status": "not_found",
                    "tweet_id": tweet_id,
                    "message": f"Tweet {tweet_id} not found",
                }

            data = response.json()
            tweet = data.get("data", {})
            includes = data.get("includes", {})
            users = {u["id"]: u for u in includes.get("users", [])}

            author = users.get(tweet.get("author_id"), {})
            metrics = tweet.get("public_metrics", {})

            return {
                "status": "success",
                "id": tweet["id"],
                "text": tweet.get("text"),
                "created_at": tweet.get("created_at"),
                "author": author.get("username"),
                "author_verified": author.get("verified", False),
                "likes": metrics.get("like_count", 0),
                "retweets": metrics.get("retweet_count", 0),
                "replies": metrics.get("reply_count", 0),
                "views": metrics.get("impression_count", 0),
                "url": f"https://x.com/{author.get('username', 'user')}/status/{tweet['id']}",
                "tweet_id": tweet_id,
            }

    except asyncio.TimeoutError:
        raise TwitterAPIError("Twitter API request timed out")
    except httpx.RequestError as e:
        raise TwitterAPIError(f"Request error: {str(e)}")
    except Exception as e:
        raise TwitterAPIError(f"Error getting tweet: {str(e)}")
