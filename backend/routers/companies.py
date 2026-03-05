from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime
import httpx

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
