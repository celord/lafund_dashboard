"""
Apify integration service for web scraping and data collection
Handles LinkedIn profile scraping, company discovery, and general web data
"""

import asyncio
from typing import Optional, Dict, List
from apify_client import ApifyClient
from config import settings


class ApifyError(Exception):
    """Custom exception for Apify API errors"""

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
        raise ApifyError("APIFY_API_TOKEN not configured in environment")
    return ApifyClient(settings.APIFY_API_TOKEN)


async def scrape_linkedin_profile(linkedin_url: str, timeout: int = 30) -> Dict:
    """
    Scrape LinkedIn profile data using Apify's LinkedIn scraper actor

    Args:
        linkedin_url: Full LinkedIn profile URL
        timeout: Timeout in seconds

    Returns:
        Dict with profile data including name, title, location, connections
    """
    if not _is_apify_configured():
        # Return mock data for demo when API is not configured
        return {
            "status": "demo_mode",
            "message": "Apify API not configured - showing demo data",
            "name": "John Doe",
            "title": "CEO & Founder",
            "location": "San Francisco, CA",
            "company": "Demo Company",
            "headline": "Building the future of tech",
            "connections": 500,
            "profile_url": linkedin_url,
        }

    try:
        client = _get_apify_client()

        # Use Apify's LinkedIn profile scraper actor
        run = client.actor("apify/linkedin-profile-scraper").call(
            run_input={
                "urls": [linkedin_url],
                "includeSkills": True,
                "includeExperience": True,
            },
            timeout_secs=timeout,
        )

        # Extract results from the run
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        if not items:
            return {
                "status": "no_data",
                "message": f"No data found for {linkedin_url}",
                "profile_url": linkedin_url,
            }

        profile = items[0]

        return {
            "status": "success",
            "name": profile.get("name", ""),
            "title": profile.get("headline", ""),
            "location": profile.get("locationName", ""),
            "company": profile.get("company", ""),
            "headline": profile.get("headline", ""),
            "connections": profile.get("connections", 0),
            "profile_url": linkedin_url,
            "skills": profile.get("skills", []),
            "experience": profile.get("experience", []),
        }

    except Exception as e:
        # Graceful fallback
        return {
            "status": "error",
            "message": f"Failed to scrape LinkedIn profile: {str(e)}",
            "profile_url": linkedin_url,
            "error": str(e),
        }


async def scrape_company_website(
    website_url: str, extract_emails: bool = True, timeout: int = 30
) -> Dict:
    """
    Scrape company website for contact info and metadata

    Args:
        website_url: Company website URL
        extract_emails: Whether to extract email addresses
        timeout: Timeout in seconds

    Returns:
        Dict with scraped contact data and metadata
    """
    if not _is_apify_configured():
        # Return mock data for demo when API is not configured
        return {
            "status": "demo_mode",
            "message": "Apify API not configured - showing demo data",
            "website_url": website_url,
            "emails": ["contact@example.com", "hello@example.com"],
            "phone": "+1-555-0123",
            "social_links": {
                "linkedin": "https://linkedin.com/company/example",
                "twitter": "https://twitter.com/example",
                "github": "https://github.com/example",
            },
        }

    try:
        client = _get_apify_client()

        # Use Apify's website content scraper
        run = client.actor("apify/web-scraper").call(
            run_input={
                "startUrls": [{"url": website_url}],
                "useApifyProxy": True,
                "pageFunction": """
async function pageFunction(context) {
    const { page, request } = context;
    
    // Extract emails
    const emails = new Set();
    const emailRegex = /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}/g;
    const pageText = await page.content();
    const matches = pageText.match(emailRegex);
    if (matches) {
        matches.forEach(email => emails.add(email));
    }
    
    // Extract social links
    const links = await page.evaluate(() => {
        return {
            linkedin: document.querySelector('a[href*="linkedin"]')?.href,
            twitter: document.querySelector('a[href*="twitter"]')?.href,
            github: document.querySelector('a[href*="github"]')?.href,
        };
    });
    
    // Extract phone numbers (basic pattern)
    const phoneRegex = /\\(?\\d{3}\\)?[- .]?\\d{3}[- .]?\\d{4}/g;
    const phones = pageText.match(phoneRegex) || [];
    
    return {
        url: request.url,
        emails: Array.from(emails),
        phones: phones,
        social: links,
    };
}
""",
            },
            timeout_secs=timeout,
        )

        # Extract results from the run
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        if not items:
            return {
                "status": "no_data",
                "message": f"No data found for {website_url}",
                "website_url": website_url,
            }

        data = items[0]

        return {
            "status": "success",
            "website_url": website_url,
            "emails": data.get("emails", []),
            "phone": data.get("phones", [{}])[0] if data.get("phones") else None,
            "social_links": data.get("social", {}),
        }

    except Exception as e:
        # Graceful fallback
        return {
            "status": "error",
            "message": f"Failed to scrape website: {str(e)}",
            "website_url": website_url,
            "error": str(e),
        }


async def search_company_info(company_name: str, timeout: int = 30) -> Dict:
    """
    Search for company information across the web using Apify

    Args:
        company_name: Name of the company to search
        timeout: Timeout in seconds

    Returns:
        Dict with company information from web search
    """
    if not _is_apify_configured():
        # Return mock data for demo
        return {
            "status": "demo_mode",
            "message": "Apify API not configured - showing demo data",
            "company_name": company_name,
            "results": [
                {
                    "title": f"{company_name} - Official Website",
                    "url": f"https://www.{company_name.lower().replace(' ', '')}.com",
                    "description": f"Learn more about {company_name} and our services",
                }
            ],
        }

    try:
        client = _get_apify_client()

        # Use Apify's Google Search Results scraper
        run = client.actor("apify/google-search-scraper").call(
            run_input={
                "queries": [company_name],
                "maxPagesPerQuery": 1,
                "languageCode": "en",
            },
            timeout_secs=timeout,
        )

        # Extract results from the run
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        return {
            "status": "success",
            "company_name": company_name,
            "results": items,
        }

    except Exception as e:
        # Graceful fallback
        return {
            "status": "error",
            "message": f"Failed to search for company info: {str(e)}",
            "company_name": company_name,
            "error": str(e),
        }


async def get_company_crunchbase_data(company_domain: str, timeout: int = 30) -> Dict:
    """
    Scrape company data from Crunchbase as a fallback

    Args:
        company_domain: Company website domain
        timeout: Timeout in seconds

    Returns:
        Dict with company data from Crunchbase
    """
    if not _is_apify_configured():
        # Return mock data for demo
        return {
            "status": "demo_mode",
            "message": "Apify API not configured - showing demo data",
            "domain": company_domain,
            "funding_total": "$5.2M",
            "funding_rounds": 2,
            "last_funding": "Series A",
            "investors": ["Sequoia Capital", "Andreessen Horowitz"],
        }

    try:
        crunchbase_url = f"https://www.crunchbase.com/search?q={company_domain}"

        client = _get_apify_client()

        # Use Apify's web scraper for Crunchbase
        run = client.actor("apify/web-scraper").call(
            run_input={
                "startUrls": [{"url": crunchbase_url}],
                "useApifyProxy": True,
                "maxRequestsPerCrawl": 1,
            },
            timeout_secs=timeout,
        )

        # Extract results from the run
        dataset_client = client.dataset(run["defaultDatasetId"])
        items = dataset_client.list_items().items

        if not items:
            return {
                "status": "no_data",
                "message": f"No Crunchbase data found for {company_domain}",
                "domain": company_domain,
            }

        return {
            "status": "success",
            "domain": company_domain,
            "data": items[0],
        }

    except Exception as e:
        # Graceful fallback
        return {
            "status": "error",
            "message": f"Failed to scrape Crunchbase data: {str(e)}",
            "domain": company_domain,
            "error": str(e),
        }
