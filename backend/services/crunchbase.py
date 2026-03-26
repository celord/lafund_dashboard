"""
Crunchbase API integration service
Handles searching for fundraise data and company information
"""

import httpx
from typing import Dict, Optional, List
from config import settings
from datetime import datetime


class CrunchbaseAPIError(Exception):
    """Custom exception for Crunchbase API errors"""

    pass


async def search_fundraise(company_name: str) -> Dict:
    """
    Search for fundraising information about a company

    Args:
        company_name: Name of the company to search

    Returns:
        Dict with fundraising data
    """
    if not settings.CRUNCHBASE_API_KEY:
        # Return mock data for demo
        return {
            "status": "demo_mode",
            "company_id": "demo_uuid_123",
            "company_name": company_name,
            "description": f"Demo company - {company_name}",
            "website": "https://example.com",
            "country": "US",
            "founded_year": 2020,
            "total_funding": 8000000,
            "stage": "Series A",
            "fundraises": [
                {
                    "round_type": "Series A",
                    "amount": 5000000,
                    "currency": "USD",
                    "announced_date": "2024-01-15",
                    "investors": ["Sequoia Capital", "Y Combinator"],
                },
                {
                    "round_type": "Seed",
                    "amount": 3000000,
                    "currency": "USD",
                    "announced_date": "2023-06-10",
                    "investors": ["AngelList"],
                },
            ],
            "employee_count": 50,
        }

    headers = {
        "X-Apikey": settings.CRUNCHBASE_API_KEY,
        "User-Agent": "LaFund-Dashboard/1.0",
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.crunchbase.com/api/v4/entities/companies/search",
                headers=headers,
                params={"name": company_name},
                timeout=10.0,
            )

            if response.status_code != 200:
                raise CrunchbaseAPIError(
                    f"Crunchbase API error: {response.status_code}"
                )

            data = response.json()

            if not data.get("entities"):
                return {
                    "status": "not_found",
                    "company": company_name,
                    "message": f"No companies found matching '{company_name}'",
                }

            company = data["entities"][0]

            # Extract fundraising information
            fundraises = company.get("fundraising_rounds", [])

            formatted_fundraises = []
            for round_data in fundraises:
                formatted_fundraises.append(
                    {
                        "round_type": round_data.get("round_type"),
                        "amount": round_data.get("amount_usd"),
                        "currency": "USD",
                        "announced_date": round_data.get("announced_on"),
                        "investors": round_data.get("investors", []),
                    }
                )

            return {
                "status": "success",
                "company_id": company.get("uuid"),
                "company_name": company.get("name"),
                "description": company.get("short_description"),
                "website": company.get("website_url"),
                "country": company.get("country_code"),
                "founded_year": company.get("founded_on_year"),
                "total_funding": company.get("total_funding_usd"),
                "stage": company.get("company_stage"),
                "fundraises": formatted_fundraises,
                "employee_count": company.get("employee_count"),
            }

    except httpx.RequestError as e:
        # Graceful fallback on error
        return {
            "status": "error",
            "company": company_name,
            "message": f"Failed to search Crunchbase: {str(e)}",
            "error": str(e),
        }
    except Exception as e:
        # Graceful fallback on error
        return {
            "status": "error",
            "company": company_name,
            "message": f"Failed to search Crunchbase: {str(e)}",
            "error": str(e),
        }


async def get_company_details(company_id: str) -> Dict:
    """
    Get detailed company information from Crunchbase

    Args:
        company_id: Crunchbase company UUID

    Returns:
        Dict with company details
    """
    if not settings.CRUNCHBASE_API_KEY:
        return {
            "status": "demo_mode",
            "message": "Crunchbase API not configured - showing demo data",
            "data": {
                "uuid": company_id,
                "name": "Demo Company",
                "description": "A demo company for testing",
                "website": "https://example.com",
                "founded_year": 2020,
                "total_funding_usd": 8000000,
                "company_stage": "Series A",
            },
        }

    headers = {"X-Apikey": settings.CRUNCHBASE_API_KEY}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.crunchbase.com/api/v4/entities/companies/{company_id}",
                headers=headers,
                timeout=10.0,
            )

            if response.status_code != 200:
                raise CrunchbaseAPIError(f"Error: {response.status_code}")

            return {"status": "success", "data": response.json()}

    except Exception as e:
        # Graceful fallback on error
        return {
            "status": "error",
            "company_id": company_id,
            "message": f"Failed to get company details: {str(e)}",
            "error": str(e),
        }


async def search_yc_companies() -> Dict:
    """
    Search for recently funded Y Combinator companies
    (Note: YC doesn't have a public API, this would use web scraping)

    Returns:
        Dict with recently funded YC companies
    """
    return {
        "status": "requires_implementation",
        "note": "YC doesn't have a public API. Use Firecrawl or web scraping",
        "alternative": "Use Crunchbase to filter companies by Y Combinator",
    }


async def get_sector_companies(sector: str, limit: int = 10) -> Dict:
    """
    Get companies in a specific sector

    Args:
        sector: Industry/sector name
        limit: Maximum number of results

    Returns:
        List of companies in sector
    """
    if not settings.CRUNCHBASE_API_KEY:
        return {
            "status": "demo_mode",
            "message": "Crunchbase API not configured - showing demo data",
            "sector": sector,
            "count": 2,
            "companies": [
                {
                    "uuid": "demo_company_1",
                    "name": f"Demo {sector} Company 1",
                    "total_funding_usd": 5000000,
                    "stage": "Series A",
                },
                {
                    "uuid": "demo_company_2",
                    "name": f"Demo {sector} Company 2",
                    "total_funding_usd": 3000000,
                    "stage": "Seed",
                },
            ],
        }

    headers = {"X-Apikey": settings.CRUNCHBASE_API_KEY}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.crunchbase.com/api/v4/entities/companies/search",
                headers=headers,
                params={"sector": sector, "limit": limit},
                timeout=10.0,
            )

            if response.status_code != 200:
                raise CrunchbaseAPIError(f"Search failed: {response.status_code}")

            companies = response.json().get("entities", [])

            return {
                "status": "success",
                "sector": sector,
                "count": len(companies),
                "companies": companies,
            }

    except Exception as e:
        raise CrunchbaseAPIError(f"Error searching sector: {str(e)}")
