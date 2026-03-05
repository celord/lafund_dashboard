from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CompanyBase(BaseModel):
    name: str
    description: Optional[str] = None
    website: Optional[str] = None
    domain: Optional[str] = None


class CompanyCreate(CompanyBase):
    pass


class Company(CompanyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class FundraisingData(BaseModel):
    company_id: int
    amount_raised: float
    currency: str = "USD"
    funding_round: str
    announcement_date: datetime
    source: str  # "crunchbase", "news", etc.


class SocialMetrics(BaseModel):
    company_id: int
    platform: str  # "x", "linkedin"
    video_url: Optional[str] = None
    likes: int = 0
    views: int = 0
    shares: int = 0
    comments: int = 0
    engagement_date: datetime


class ContactInfo(BaseModel):
    company_id: int
    name: str
    title: str
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    twitter_handle: Optional[str] = None
    source: str  # "apollo", "hunter", "manual"


class DraftMessage(BaseModel):
    company_id: int
    recipient_handle: str
    message_content: str
    performance_context: dict  # likes, views, amount_raised, etc.
    created_at: datetime


class CompanyDashboardData(BaseModel):
    """Complete dashboard data for a company"""

    company: Company
    fundraising: Optional[FundraisingData] = None
    social_metrics: dict  # platform -> SocialMetrics
    contacts: list[ContactInfo] = []
    latest_draft: Optional[DraftMessage] = None
