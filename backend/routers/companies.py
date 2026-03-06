from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime
import logging

from services import crunchbase, twitter

logger = logging.getLogger(__name__)
router = APIRouter()

# In-memory storage for demo (replace with database in production)
companies_db = {}
next_id = 1


@router.get("/")
async def list_companies(
    skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)
):
    """List all tracked companies"""
    companies_list = list(companies_db.values())
    return {"total": len(companies_list), "items": companies_list[skip : skip + limit]}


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


@router.get("/{company_id}")
async def get_company(company_id: int):
    """Get detailed company data with all metrics"""
    if company_id not in companies_db:
        raise HTTPException(status_code=404, detail="Company not found")

    return companies_db[company_id]


@router.get("/search/{query}")
async def search_companies(query: str):
    """Search companies by name"""
    results = [c for c in companies_db.values() if query.lower() in c["name"].lower()]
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
