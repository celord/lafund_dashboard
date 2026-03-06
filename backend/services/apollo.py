"""
Apollo.io API integration service
Handles contact enrichment and person/company lookup
"""

import httpx
from typing import Dict, Optional, List
from config import settings


class ApolloAPIError(Exception):
    """Custom exception for Apollo API errors"""

    pass


async def enrich_company_contacts(company_domain: str) -> Dict:
    """
    Enrich a company with contact information from Apollo.io

    Args:
        company_domain: Company domain (e.g., 'example.com')

    Returns:
        Dict with enriched contact data
    """
    if not settings.APOLLO_API_KEY:
        # Return mock data for demo
        return {
            "status": "demo_mode",
            "message": "Apollo API not configured",
            "mock_data": {
                "domain": company_domain,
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
            },
        }

    headers = {"Content-Type": "application/json", "X-Api-Key": settings.APOLLO_API_KEY}

    payload = {
        "domain": company_domain,
        "limit": 10,  # Get up to 10 contacts
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.apollo.io/v1/contacts/enrichment",
                headers=headers,
                json=payload,
                timeout=10.0,
            )

            if response.status_code != 200:
                raise ApolloAPIError(
                    f"Apollo API error: {response.status_code} - {response.text}"
                )

            data = response.json()

            contacts = []
            for person in data.get("people", []):
                contacts.append(
                    {
                        "name": person.get("name"),
                        "title": person.get("title"),
                        "email": person.get("email"),
                        "phone": person.get("phone_number"),
                        "linkedin_url": person.get("linkedin_url"),
                        "twitter_handle": person.get("twitter_url", "").replace(
                            "https://twitter.com/", "@"
                        ),
                        "confidence_score": person.get("email_confidence_score", 0),
                    }
                )

            return {
                "status": "success",
                "domain": company_domain,
                "contacts_found": len(contacts),
                "contacts": contacts,
            }

    except httpx.RequestError as e:
        raise ApolloAPIError(f"Request error: {str(e)}")
    except Exception as e:
        raise ApolloAPIError(f"Error enriching contacts: {str(e)}")


async def search_founder_by_email(email: str) -> Dict:
    """
    Get founder information using their email

    Args:
        email: Founder's email address

    Returns:
        Dict with founder information
    """
    if not settings.APOLLO_API_KEY:
        return {
            "status": "demo_mode",
            "message": "Apollo API not configured - showing demo data",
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

    headers = {"Content-Type": "application/json", "X-Api-Key": settings.APOLLO_API_KEY}

    payload = {"email": email}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.apollo.io/v1/people/match",
                headers=headers,
                json=payload,
                timeout=10.0,
            )

            if response.status_code != 200:
                raise ApolloAPIError(f"Search failed: {response.status_code}")

            person = response.json().get("person", {})

            return {
                "status": "success",
                "email": email,
                "person": {
                    "name": person.get("name"),
                    "title": person.get("title"),
                    "company_name": person.get("company_name"),
                    "company_domain": person.get("company_domain"),
                    "phone": person.get("phone_number"),
                    "linkedin": person.get("linkedin_url"),
                    "twitter": person.get("twitter_url"),
                },
            }

    except Exception as e:
        raise ApolloAPIError(f"Error searching by email: {str(e)}")


async def find_company_decision_makers(company_domain: str) -> Dict:
    """
    Find key decision makers (founders, C-suite) at a company

    Args:
        company_domain: Company domain

    Returns:
        List of decision makers with contact info
    """
    if not settings.APOLLO_API_KEY:
        return {
            "status": "demo_mode",
            "message": "Apollo API not configured - showing demo data",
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

    headers = {"Content-Type": "application/json", "X-Api-Key": settings.APOLLO_API_KEY}

    # Search for people with senior titles
    payload = {
        "domain": company_domain,
        "seniority_levels": ["founder", "c_suite", "vp"],
        "limit": 20,
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.apollo.io/v1/contacts/search",
                headers=headers,
                json=payload,
                timeout=10.0,
            )

            if response.status_code != 200:
                raise ApolloAPIError(f"Search failed: {response.status_code}")

            people = response.json().get("contacts", [])

            decision_makers = []
            for person in people:
                decision_makers.append(
                    {
                        "name": person.get("name"),
                        "title": person.get("title"),
                        "seniority": person.get("seniority_level"),
                        "email": person.get("email"),
                        "phone": person.get("phone_number"),
                        "linkedin": person.get("linkedin_url"),
                    }
                )

            return {
                "status": "success",
                "domain": company_domain,
                "decision_makers": len(decision_makers),
                "people": decision_makers,
            }

    except Exception as e:
        raise ApolloAPIError(f"Error finding decision makers: {str(e)}")
