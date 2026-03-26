from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import datetime
import logging
import re

from services import crunchbase, twitter, linkedin

logger = logging.getLogger(__name__)
router = APIRouter()

# In-memory storage for demo (replace with database in production)
companies_db = {}
next_id = 1

DEMO_COMPANIES = [
    {
        "name": "QuantumLeap AI",
        "website": "https://quantumleap.ai",
        "twitter_handle": "quantumleapai",
        "linkedin_url": "https://linkedin.com/company/quantumleap-ai",
        "fundraising": {
            "status": "success",
            "total_raised": 5200000,
            "last_round": "Series A",
            "last_round_amount": 4000000,
            "last_round_date": "2024-02-15",
            "rounds": [
                {"type": "Seed", "amount": 1200000, "date": "2023-03-10"},
                {"type": "Series A", "amount": 4000000, "date": "2024-02-15"},
            ],
        },
        "social_metrics": {
            "twitter": {
                "status": "demo_mode",
                "videos_found": 3,
                "tweets": [
                    {
                        "id": "ql_tweet_1",
                        "text": "Excited to announce our $4M Series A! 🚀 Building the future of quantum computing.",
                        "likes": 892,
                        "retweets": 234,
                        "replies": 45,
                        "views": 15600,
                    },
                    {
                        "id": "ql_tweet_2",
                        "text": "Launch day! Check out our product demo video.",
                        "likes": 456,
                        "retweets": 123,
                        "replies": 28,
                        "views": 8900,
                    },
                ],
            }
        },
        "contacts": [
            {
                "name": "Dr. Sarah Chen",
                "title": "CEO & Co-Founder",
                "email": "sarah@quantumleap.ai",
                "phone": "+1-555-0123",
                "linkedin": "https://linkedin.com/in/sarahchen",
                "twitter": "sarahchen_ai",
            }
        ],
        "launch_videos": [
            {
                "url": "https://x.com/quantumleapai/status/1234567890",
                "platform": "x",
                "metrics": {"likes": 892, "views": 15600, "retweets": 234},
            },
            {
                "url": "https://linkedin.com/posts/activity-7890123456789",
                "platform": "linkedin",
                "metrics": {"likes": 456, "views": 8900, "comments": 28},
            },
        ],
    },
    {
        "name": "GreenStack",
        "website": "https://greenstack.io",
        "twitter_handle": "greenstack",
        "fundraising": {
            "status": "success",
            "total_raised": 2800000,
            "last_round": "Seed",
            "last_round_amount": 2800000,
            "last_round_date": "2024-01-20",
            "rounds": [
                {"type": "Pre-Seed", "amount": 500000, "date": "2023-06-01"},
                {"type": "Seed", "amount": 2800000, "date": "2024-01-20"},
            ],
        },
        "social_metrics": {
            "twitter": {
                "status": "demo_mode",
                "videos_found": 2,
                "tweets": [
                    {
                        "id": "gs_tweet_1",
                        "text": "We're building sustainable cloud infrastructure. Seed round closed!",
                        "likes": 234,
                        "retweets": 67,
                        "replies": 19,
                        "views": 5600,
                    },
                ],
            }
        },
        "contacts": [
            {
                "name": "Marcus Johnson",
                "title": "Founder & CEO",
                "email": "marcus@greenstack.io",
                "phone": "+1-555-0456",
                "linkedin": "https://linkedin.com/in/marcusj",
            }
        ],
        "launch_videos": [],
    },
    {
        "name": "NeuroFlow",
        "website": "https://neuroflow.health",
        "twitter_handle": "neuroflow",
        "fundraising": {
            "status": "success",
            "total_raised": 12500000,
            "last_round": "Series A",
            "last_round_amount": 10000000,
            "last_round_date": "2024-03-01",
            "rounds": [
                {"type": "Seed", "amount": 2500000, "date": "2023-05-15"},
                {"type": "Series A", "amount": 10000000, "date": "2024-03-01"},
            ],
        },
        "social_metrics": {
            "twitter": {
                "status": "demo_mode",
                "videos_found": 4,
                "tweets": [
                    {
                        "id": "nf_tweet_1",
                        "text": "Series A complete! $10M to revolutionize mental health.",
                        "likes": 1245,
                        "retweets": 456,
                        "replies": 89,
                        "views": 28000,
                    },
                    {
                        "id": "nf_tweet_2",
                        "text": "Watch our launch video - transforming brain health!",
                        "likes": 678,
                        "retweets": 189,
                        "replies": 34,
                        "views": 14500,
                    },
                ],
            }
        },
        "contacts": [
            {
                "name": "Dr. Emily Rodriguez",
                "title": "CEO",
                "email": "emily@neuroflow.health",
                "phone": "+1-555-0789",
                "linkedin": "https://linkedin.com/in/emilyrodriguez",
                "twitter": "emilyrodriguez_md",
            }
        ],
        "launch_videos": [],
    },
    {
        "name": "RoboServe",
        "website": "https://roboserve.ai",
        "twitter_handle": "roboserve",
        "fundraising": {
            "status": "success",
            "total_raised": 850000,
            "last_round": "Pre-Seed",
            "last_round_amount": 850000,
            "last_round_date": "2023-11-10",
            "rounds": [
                {"type": "Pre-Seed", "amount": 850000, "date": "2023-11-10"},
            ],
        },
        "social_metrics": {
            "twitter": {
                "status": "demo_mode",
                "videos_found": 1,
                "tweets": [
                    {
                        "id": "rs_tweet_1",
                        "text": "First look at our restaurant robots!",
                        "likes": 89,
                        "retweets": 23,
                        "replies": 12,
                        "views": 2100,
                    },
                ],
            }
        },
        "contacts": [
            {
                "name": "Alex Kim",
                "title": "Founder",
                "email": "alex@roboserve.ai",
                "phone": "+1-555-0321",
                "linkedin": "https://linkedin.com/in/alexkim",
            }
        ],
        "launch_videos": [],
    },
    {
        "name": "FinanceIQ",
        "website": "https://financeiq.io",
        "twitter_handle": "financeiq",
        "fundraising": {
            "status": "success",
            "total_raised": 3200000,
            "last_round": "Seed",
            "last_round_amount": 3200000,
            "last_round_date": "2024-02-28",
            "rounds": [
                {"type": "Seed", "amount": 3200000, "date": "2024-02-28"},
            ],
        },
        "social_metrics": {
            "twitter": {
                "status": "demo_mode",
                "videos_found": 2,
                "tweets": [
                    {
                        "id": "fiq_tweet_1",
                        "text": "AI-powered financial advice for everyone. Seed round closed!",
                        "likes": 312,
                        "retweets": 78,
                        "replies": 24,
                        "views": 7200,
                    },
                ],
            }
        },
        "contacts": [
            {
                "name": "Jennifer Walsh",
                "title": "CEO",
                "email": "jennifer@financeiq.io",
                "phone": "+1-555-0654",
                "linkedin": "https://linkedin.com/in/jenniferwalsh",
            }
        ],
        "launch_videos": [],
    },
    {
        "name": "EduVerse",
        "website": "https://eduverse.com",
        "twitter_handle": "eduverse",
        "fundraising": {
            "status": "success",
            "total_raised": 1800000,
            "last_round": "Seed",
            "last_round_amount": 1800000,
            "last_round_date": "2024-01-05",
            "rounds": [
                {"type": "Pre-Seed", "amount": 400000, "date": "2023-08-20"},
                {"type": "Seed", "amount": 1800000, "date": "2024-01-05"},
            ],
        },
        "social_metrics": {
            "twitter": {
                "status": "demo_mode",
                "videos_found": 2,
                "tweets": [
                    {
                        "id": "ev_tweet_1",
                        "text": "The future of education is here. Check out our demo!",
                        "likes": 189,
                        "retweets": 45,
                        "replies": 15,
                        "views": 4200,
                    },
                ],
            }
        },
        "contacts": [
            {
                "name": "David Park",
                "title": "Founder & CEO",
                "email": "david@eduverse.com",
                "phone": "+1-555-0987",
                "linkedin": "https://linkedin.com/in/davidpark",
            }
        ],
        "launch_videos": [],
    },
    {
        "name": "MediSync",
        "website": "https://medisync.health",
        "twitter_handle": "medisync",
        "fundraising": {
            "status": "success",
            "total_raised": 6500000,
            "last_round": "Series A",
            "last_round_amount": 5000000,
            "last_round_date": "2024-02-10",
            "rounds": [
                {"type": "Seed", "amount": 1500000, "date": "2023-04-12"},
                {"type": "Series A", "amount": 5000000, "date": "2024-02-10"},
            ],
        },
        "social_metrics": {
            "twitter": {
                "status": "demo_mode",
                "videos_found": 3,
                "tweets": [
                    {
                        "id": "ms_tweet_1",
                        "text": "Series A closed! $5M to sync healthcare data.",
                        "likes": 567,
                        "retweets": 145,
                        "replies": 38,
                        "views": 11200,
                    },
                ],
            }
        },
        "contacts": [
            {
                "name": "Dr. Rachel Stone",
                "title": "CEO",
                "email": "rachel@medisync.health",
                "phone": "+1-555-0147",
                "linkedin": "https://linkedin.com/in/rachelstone",
                "twitter": "drachelstone",
            }
        ],
        "launch_videos": [],
    },
    {
        "name": "AgriDrone",
        "website": "https://agridrone.tech",
        "twitter_handle": "agridronetech",
        "fundraising": {
            "status": "success",
            "total_raised": 950000,
            "last_round": "Pre-Seed",
            "last_round_amount": 950000,
            "last_round_date": "2023-12-15",
            "rounds": [
                {"type": "Pre-Seed", "amount": 950000, "date": "2023-12-15"},
            ],
        },
        "social_metrics": {
            "twitter": {
                "status": "demo_mode",
                "videos_found": 1,
                "tweets": [
                    {
                        "id": "ad_tweet_1",
                        "text": "Drones meeting farming. Pre-seed closed!",
                        "likes": 145,
                        "retweets": 34,
                        "replies": 8,
                        "views": 2800,
                    },
                ],
            }
        },
        "contacts": [
            {
                "name": "Tom Martinez",
                "title": "Founder",
                "email": "tom@agridrone.tech",
                "phone": "+1-555-0258",
                "linkedin": "https://linkedin.com/in/tommartinez",
            }
        ],
        "launch_videos": [],
    },
    {
        "name": "CyberShield",
        "website": "https://cybershield.security",
        "twitter_handle": "cybershield",
        "fundraising": {
            "status": "success",
            "total_raised": 4500000,
            "last_round": "Series A",
            "last_round_amount": 3500000,
            "last_round_date": "2024-03-05",
            "rounds": [
                {"type": "Seed", "amount": 1000000, "date": "2023-07-22"},
                {"type": "Series A", "amount": 3500000, "date": "2024-03-05"},
            ],
        },
        "social_metrics": {
            "twitter": {
                "status": "demo_mode",
                "videos_found": 2,
                "tweets": [
                    {
                        "id": "cs_tweet_1",
                        "text": "$3.5M Series A! Protecting businesses from cyber threats.",
                        "likes": 423,
                        "retweets": 112,
                        "replies": 29,
                        "views": 9800,
                    },
                ],
            }
        },
        "contacts": [
            {
                "name": "Lisa Chen",
                "title": "CEO",
                "email": "lisa@cybershield.security",
                "phone": "+1-555-0369",
                "linkedin": "https://linkedin.com/in/lisachen",
                "twitter": "lisachen_sec",
            }
        ],
        "launch_videos": [],
    },
    {
        "name": "LogiChain",
        "website": "https://logichain.io",
        "twitter_handle": "logichain",
        "fundraising": {
            "status": "success",
            "total_raised": 2200000,
            "last_round": "Seed",
            "last_round_amount": 2200000,
            "last_round_date": "2024-01-25",
            "rounds": [
                {"type": "Seed", "amount": 2200000, "date": "2024-01-25"},
            ],
        },
        "social_metrics": {
            "twitter": {
                "status": "demo_mode",
                "videos_found": 2,
                "tweets": [
                    {
                        "id": "lc_tweet_1",
                        "text": "Blockchain meets supply chain. Seed round complete!",
                        "likes": 267,
                        "retweets": 67,
                        "replies": 18,
                        "views": 5900,
                    },
                ],
            }
        },
        "contacts": [
            {
                "name": "Mike Thompson",
                "title": "Founder & CEO",
                "email": "mike@logichain.io",
                "phone": "+1-555-0741",
                "linkedin": "https://linkedin.com/in/mikethompson",
            }
        ],
        "launch_videos": [],
    },
]


def extract_tweet_id_from_url(url: str) -> Optional[str]:
    """
    Extract tweet ID from X/Twitter URL
    Handles formats like: https://x.com/user/status/1234567890
    """
    match = re.search(r"/status/(\d+)", url)
    return match.group(1) if match else None


@router.get("/")
async def list_companies(
    skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)
):
    """List all tracked companies"""
    companies_list = list(companies_db.values())
    return {"total": len(companies_list), "items": companies_list[skip: skip + limit]}


@router.post("/")
async def create_company(name: str, website: Optional[str] = None):
    """Add a new company to track"""
    global next_id
    company = {
        "id": next_id,
        "name": name,
        "website": website,
        "created_at": datetime.now().isoformat(),
        "status": "pending_enrichment",
        "social_metrics": {},
        "fundraising": None,
        "contacts": [],
    }
    companies_db[next_id] = company
    next_id += 1
    return company


@router.post("/seed-demo")
async def seed_demo_companies():
    """Seed the database with 10 demo companies for testing"""
    global next_id

    companies_db.clear()
    next_id = 1

    for demo in DEMO_COMPANIES:
        company = {
            "id": next_id,
            "name": demo["name"],
            "website": demo["website"],
            "twitter_handle": demo.get("twitter_handle"),
            "linkedin_url": demo.get("linkedin_url"),
            "created_at": datetime.now().isoformat(),
            "status": "enriched",
            "social_metrics": demo.get("social_metrics", {}),
            "fundraising": demo.get("fundraising"),
            "contacts": demo.get("contacts", []),
            "launch_videos": demo.get("launch_videos", []),
        }
        companies_db[next_id] = company
        next_id += 1

    return {
        "status": "success",
        "message": f"Seeded {len(DEMO_COMPANIES)} demo companies",
        "total_companies": len(companies_db),
    }


@router.get("/{company_id}")
async def get_company(company_id: int):
    """Get detailed company data with all metrics"""
    if company_id not in companies_db:
        raise HTTPException(status_code=404, detail="Company not found")

    return companies_db[company_id]


@router.get("/search/{query}")
async def search_companies(query: str):
    """Search companies by name"""
    results = [c for c in companies_db.values() if query.lower()
               in c["name"].lower()]
    return {"results": results}


@router.post("/{company_id}/enrich-social")
async def enrich_social_metrics(company_id: int):
    """Fetch and enrich social media metrics for a company"""
    if company_id not in companies_db:
        raise HTTPException(status_code=404, detail="Company not found")

    company = companies_db[company_id]

    try:
        # Search for launch videos on Twitter
        twitter_results = await twitter.search_launch_videos(company["name"])
        company["social_metrics"]["twitter"] = twitter_results
        company["status"] = "enriched"
        print(twitter_results)
        return {
            "status": "success",
            "company_id": company_id,
            "metrics": twitter_results,
        }
    except Exception as e:
        logger.error(
            f"Error enriching social metrics for company {company_id}", exc_info=True
        )
        raise HTTPException(
            status_code=500, detail=f"Error enriching metrics: {str(e)}"
        )


@router.post("/{company_id}/enrich-fundraising")
async def enrich_fundraising_data(company_id: int):
    """Fetch fundraising information for a company from Crunchbase"""
    if company_id not in companies_db:
        raise HTTPException(status_code=404, detail="Company not found")

    company = companies_db[company_id]

    try:
        # Search Crunchbase for fundraise info
        fundraise_data = await crunchbase.search_fundraise(company["name"])
        company["fundraising"] = fundraise_data
        company["status"] = "enriched"

        return {"status": "success", "company_id": company_id, "data": fundraise_data}
    except Exception as e:
        logger.error(
            f"Error enriching fundraising data for company {company_id}", exc_info=True
        )
        raise HTTPException(
            status_code=500, detail=f"Error enriching fundraising: {str(e)}"
        )


@router.post("/launch-video/analyze")
async def analyze_launch_video(
    url: str = Query(..., description="Launch video URL from X or LinkedIn"),
):
    """
    Analyze a specific launch video URL and extract metrics

    Args:
        url: The full URL to the launch video (X or LinkedIn)

    Returns:
        Dict with video metrics and engagement data
    """
    try:
        # Check if it's an X/Twitter URL
        if "x.com" in url or "twitter.com" in url:
            tweet_id = extract_tweet_id_from_url(url)
            if not tweet_id:
                raise HTTPException(
                    status_code=400, detail="Invalid X/Twitter URL format"
                )

            metrics = await twitter.get_tweet_by_id(tweet_id)
            return {
                "status": "success",
                "platform": "x",
                "url": url,
                "metrics": metrics,
            }

        # Check if it's a LinkedIn URL
        elif "linkedin.com" in url:
            # LinkedIn post IDs are in different formats
            # Extract the post ID from the URL
            match = re.search(r"activity-(\d+)", url) or re.search(
                r"posts/([A-Za-z0-9-_]+)", url
            )
            if not match:
                raise HTTPException(
                    status_code=400, detail="Invalid LinkedIn URL format"
                )

            post_id = match.group(1)
            metrics = await linkedin.get_post_metrics(post_id)
            return {
                "status": "success",
                "platform": "linkedin",
                "url": url,
                "metrics": metrics,
            }

        else:
            raise HTTPException(
                status_code=400,
                detail="URL must be from X (x.com/twitter.com) or LinkedIn",
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing launch video: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500, detail=f"Error analyzing video: {str(e)}")


@router.post("/{company_id}/add-launch-videos")
async def add_launch_videos(
    company_id: int,
    video_urls: List[str] = Query(...,
                                  description="List of launch video URLs"),
):
    """
    Add multiple launch video URLs to a company and fetch metrics

    Args:
        company_id: The company ID
        video_urls: List of launch video URLs

    Returns:
        Dict with all video metrics aggregated
    """
    if company_id not in companies_db:
        raise HTTPException(status_code=404, detail="Company not found")

    company = companies_db[company_id]

    try:
        # Initialize or update videos list
        if "launch_videos" not in company:
            company["launch_videos"] = []

        video_metrics = []

        for url in video_urls:
            try:
                # Check if it's an X/Twitter URL
                if "x.com" in url or "twitter.com" in url:
                    tweet_id = extract_tweet_id_from_url(url)
                    if tweet_id:
                        metrics = await twitter.get_tweet_by_id(tweet_id)
                        video_metrics.append(
                            {
                                "url": url,
                                "platform": "x",
                                "metrics": metrics,
                                "added_at": datetime.now().isoformat(),
                            }
                        )

                # Check if it's a LinkedIn URL
                elif "linkedin.com" in url:
                    match = re.search(r"activity-(\d+)", url) or re.search(
                        r"posts/([A-Za-z0-9-_]+)", url
                    )
                    if match:
                        post_id = match.group(1)
                        metrics = await linkedin.get_post_metrics(post_id)
                        video_metrics.append(
                            {
                                "url": url,
                                "platform": "linkedin",
                                "metrics": metrics,
                                "added_at": datetime.now().isoformat(),
                            }
                        )

            except Exception as e:
                logger.warning(f"Error processing URL {url}: {str(e)}")
                video_metrics.append(
                    {
                        "url": url,
                        "error": str(e),
                        "added_at": datetime.now().isoformat(),
                    }
                )

        company["launch_videos"] = video_metrics
        company["status"] = "videos_added"

        # Calculate aggregate metrics
        total_likes = sum(
            v.get("metrics", {}).get("likes", 0)
            for v in video_metrics
            if "metrics" in v
        )
        total_views = sum(
            v.get("metrics", {}).get("views", 0)
            for v in video_metrics
            if "metrics" in v
        )

        return {
            "status": "success",
            "company_id": company_id,
            "videos_processed": len(video_metrics),
            "total_likes": total_likes,
            "total_views": total_views,
            "videos": video_metrics,
        }

    except Exception as e:
        logger.error(
            f"Error adding launch videos for company {company_id}", exc_info=True
        )
        raise HTTPException(
            status_code=500, detail=f"Error adding videos: {str(e)}")
