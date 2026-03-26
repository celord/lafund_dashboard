from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from services import apollo, crunchbase, apify

router = APIRouter()


@router.post("/enrich/{company_id}")
async def enrich_contact_info(company_id: int):
    """Enrich company with contact information from Apollo.io"""
    # In production, get company domain from database using company_id
    # For now, we'll use a mock domain
    domain = "example.com"

    try:
        contacts = await apollo.enrich_company_contacts(domain)
        return {
            "company_id": company_id,
            "enrichment": contacts,
            "enriched_at": "2024-03-04T00:00:00Z",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Enrichment error: {str(e)}")


@router.get("/apollo-lookup")
async def apollo_lookup(domain: str = Query(..., description="Company domain")):
    """Lookup company contacts via Apollo.io API"""
    try:
        results = await apollo.enrich_company_contacts(domain)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lookup error: {str(e)}")


@router.get("/apollo-decision-makers")
async def apollo_find_decision_makers(
    domain: str = Query(..., description="Company domain"),
):
    """Find key decision makers at a company via Apollo.io"""
    try:
        results = await apollo.find_company_decision_makers(domain)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")


@router.get("/apollo-person")
async def apollo_search_person(email: str = Query(..., description="Person's email")):
    """Lookup person information via Apollo.io"""
    try:
        results = await apollo.search_founder_by_email(email)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")


@router.get("/crunchbase-company")
async def crunchbase_lookup(name: str = Query(..., description="Company name")):
    """Lookup company fundraising data via Crunchbase"""
    try:
        results = await crunchbase.search_fundraise(name)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lookup error: {str(e)}")


@router.get("/apify-linkedin-profile")
async def apify_linkedin_profile(
    url: str = Query(..., description="LinkedIn profile URL"),
):
    """Scrape LinkedIn profile data using Apify"""
    try:
        results = await apify.scrape_linkedin_profile(url)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LinkedIn scrape error: {str(e)}")


@router.get("/apify-company-website")
async def apify_company_website(
    url: str = Query(..., description="Company website URL"),
    extract_emails: bool = Query(True, description="Extract email addresses"),
):
    """Scrape company website for contact info using Apify"""
    try:
        results = await apify.scrape_company_website(url, extract_emails)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Website scrape error: {str(e)}")


@router.get("/apify-company-search")
async def apify_company_search(
    name: str = Query(..., description="Company name to search"),
):
    """Search for company information using Apify web search"""
    try:
        results = await apify.search_company_info(name)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")


@router.get("/apify-crunchbase-data")
async def apify_crunchbase_data(domain: str = Query(..., description="Company domain")):
    """Scrape Crunchbase data using Apify as fallback"""
    try:
        results = await apify.get_company_crunchbase_data(domain)
        return results
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Crunchbase scrape error: {str(e)}"
        )
