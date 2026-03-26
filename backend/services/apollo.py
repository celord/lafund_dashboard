"""
Contact enrichment using Apify Leads Finder
Handles contact enrichment and person/company lookup
"""

from typing import Dict, Optional, List
from apify_client import ApifyClient
from config import settings


class LeadsAPIError(Exception):
    """Custom exception for Leads API errors"""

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
        raise LeadsAPIError("APIFY_API_TOKEN not configured")
    return ApifyClient(settings.APIFY_API_TOKEN)


async def enrich_company_contacts(company_domain: str) -> Dict:
    """
    Enrich a company with contact information using Apify Leads Finder

    Args:
        company_domain: Company domain (e.g., 'example.com')

    Returns:
        Dict with enriched contact data
    """
    if not _is_apify_configured():
        # Return demo data for demo mode
        return {
            "status": "demo_mode",
            "message": "Apify API not configured - showing demo data",
            "domain": company_domain,
            "contacts_found": 2,
            "contacts": [
                {
                    "name": "John Doe",
                    "title": "Founder & CEO",
                    "email": f"john@{company_domain}",
                    "phone": "+1-555-0100",
                    "linkedin_url": "https://linkedin.com/in/johndoe",
                    "twitter_handle": "@johndoe",
                    "confidence_score": 0.95,
                },
                {
                    "name": "Jane Smith",
                    "title": "Head of Growth",
                    "email": f"jane@{company_domain}",
                    "phone": "+1-555-0101",
                    "linkedin_url": "https://linkedin.com/in/janesmith",
                    "twitter_handle": "@janesmith",
                    "confidence_score": 0.92,
                },
            ],
        }

    try:
        client = _get_apify_client()

        # Use Apify Leads Finder to get contacts
        run = client.actor("code_crafter/leads-finder").call(
            run_input={
                "search_term": company_domain,
                "max_results": 10,
            }
        )

        # Extract results
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        if not items:
            return {
                "status": "no_data",
                "domain": company_domain,
                "message": f"No contacts found for {company_domain}",
                "contacts_found": 0,
                "contacts": [],
            }

        # Format contacts
        contacts = []
        for lead in items[:10]:
            contacts.append(
                {
                    "name": lead.get("name", ""),
                    "title": lead.get("title", ""),
                    "email": lead.get("email", ""),
                    "phone": lead.get("phone", ""),
                    "linkedin_url": lead.get("linkedin", ""),
                    "twitter_handle": lead.get("twitter", "").replace(
                        "https://twitter.com/", "@"
                    ),
                    "confidence_score": lead.get("confidence_score", 0.8),
                }
            )

        return {
            "status": "success",
            "domain": company_domain,
            "contacts_found": len(contacts),
            "contacts": contacts,
        }

    except Exception as e:
        # Graceful fallback to demo data
        return {
            "status": "error",
            "domain": company_domain,
            "message": f"Failed to find contacts: {str(e)}",
            "error": str(e),
            "contacts_found": 0,
            "contacts": [],
        }


async def search_founder_by_email(email: str) -> Dict:
    """
    Get founder information using their email via LinkedIn scraping

    Args:
        email: Founder's email address

    Returns:
        Dict with founder information
    """
    if not _is_apify_configured():
        return {
            "status": "demo_mode",
            "message": "Apify API not configured - showing demo data",
            "email": email,
            "person": {
                "name": "Demo Founder",
                "title": "Founder & CEO",
                "company_name": "Demo Company",
                "company_domain": "demo.com",
                "phone": "+1-555-0100",
                "linkedin": "https://linkedin.com/in/demo-founder",
                "twitter": "https://twitter.com/demo_founder",
            },
        }

    try:
        client = _get_apify_client()

        # Search for the person by email domain
        domain = email.split("@")[1]

        run = client.actor("code_crafter/leads-finder").call(
            run_input={
                "search_term": email,
                "max_results": 1,
            }
        )

        # Extract results
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        if not items:
            return {
                "status": "not_found",
                "email": email,
                "message": f"No person found with email {email}",
            }

        person_data = items[0]

        return {
            "status": "success",
            "email": email,
            "person": {
                "name": person_data.get("name", ""),
                "title": person_data.get("title", ""),
                "company_name": person_data.get("company", ""),
                "company_domain": domain,
                "phone": person_data.get("phone", ""),
                "linkedin": person_data.get("linkedin", ""),
                "twitter": person_data.get("twitter", ""),
            },
        }

    except Exception as e:
        return {
            "status": "error",
            "email": email,
            "message": f"Error searching by email: {str(e)}",
            "error": str(e),
        }


async def find_company_decision_makers(company_domain: str) -> Dict:
    """
    Find key decision makers (founders, C-suite) at a company using Apify

    Args:
        company_domain: Company domain

    Returns:
        List of decision makers with contact info
    """
    if not _is_apify_configured():
        return {
            "status": "demo_mode",
            "message": "Apify API not configured - showing demo data",
            "domain": company_domain,
            "decision_makers": 2,
            "people": [
                {
                    "name": "John Founder",
                    "title": "Founder & CEO",
                    "seniority": "founder",
                    "email": f"john@{company_domain}",
                    "phone": "+1-555-0100",
                    "linkedin": "https://linkedin.com/in/john-founder",
                },
                {
                    "name": "Sarah CTO",
                    "title": "CTO",
                    "seniority": "c_suite",
                    "email": f"sarah@{company_domain}",
                    "phone": "+1-555-0101",
                    "linkedin": "https://linkedin.com/in/sarah-cto",
                },
            ],
        }

    try:
        client = _get_apify_client()

        # Use Apify Leads Finder to find decision makers
        run = client.actor("code_crafter/leads-finder").call(
            run_input={
                "search_term": company_domain,
                "max_results": 20,
            }
        )

        # Extract results
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        # Filter for senior roles (founders, C-level, VPs)
        decision_makers = []
        senior_keywords = [
            "founder",
            "ceo",
            "cto",
            "cfo",
            "coo",
            "president",
            "vp ",
            "vice president",
        ]

        for person in items:
            title = (person.get("title", "") or "").lower()
            if any(keyword in title for keyword in senior_keywords):
                decision_makers.append(
                    {
                        "name": person.get("name", ""),
                        "title": person.get("title", ""),
                        "seniority": "senior"
                        if any(keyword in title for keyword in senior_keywords)
                        else "standard",
                        "email": person.get("email", ""),
                        "phone": person.get("phone", ""),
                        "linkedin": person.get("linkedin", ""),
                    }
                )

        return {
            "status": "success",
            "domain": company_domain,
            "decision_makers": len(decision_makers),
            "people": decision_makers[:10],  # Limit to 10
        }

    except Exception as e:
        return {
            "status": "error",
            "domain": company_domain,
            "message": f"Error finding decision makers: {str(e)}",
            "error": str(e),
            "decision_makers": 0,
            "people": [],
        }
