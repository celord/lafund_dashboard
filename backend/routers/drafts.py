from fastapi import APIRouter, HTTPException, Body
from typing import Optional, Dict, List
from datetime import datetime
import logging
import httpx

from config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

# Store drafts in memory (replace with database in production)
drafts_db = {}


async def generate_dm_with_claude(
    company_name: str, recipient_handle: str, performance_metrics: Dict
) -> str:
    """
    Generate a personalized DM using Claude API

    Args:
        company_name: Name of the company
        recipient_handle: Twitter handle of the founder
        performance_metrics: Dict with engagement data

    Returns:
        Generated message string
    """
    if not settings.CLAUDE_API_KEY:
        # Fall back to basic generation without Claude
        return _generate_basic_dm(company_name, recipient_handle, performance_metrics)

    likes = performance_metrics.get("likes", 0)
    views = performance_metrics.get("views", 0)
    amount_raised = performance_metrics.get("amount_raised", 0)
    product_name = performance_metrics.get("product_name", "your product")

    prompt = f"""Generate a personalized, warm, and encouraging direct message for a founder. 
The founder @{recipient_handle} just launched {product_name} from {company_name} and raised ${amount_raised:,}.
Their launch video got {likes} likes and {views:,} views.

The message should:
- Be brief and friendly (under 3 sentences)
- Acknowledge their fundraising achievement
- Offer genuine, practical help
- Not be salesy or pushy
- Sound like it's from someone who genuinely wants to help

Generate only the message content, no additional text."""

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": settings.CLAUDE_API_KEY,
                    "anthropic-version": "2023-06-01",
                },
                json={
                    "model": "claude-3-5-sonnet-20241022",
                    "max_tokens": 300,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=15.0,
            )

            if response.status_code == 200:
                data = response.json()
                content = data.get("content", [{}])[0].get("text", "")
                return content
            else:
                logger.warning(
                    f"Claude API error: {response.status_code}, falling back to basic generation"
                )
                return _generate_basic_dm(
                    company_name, recipient_handle, performance_metrics
                )

    except Exception as e:
        logger.warning(
            f"Error calling Claude API: {str(e)}, falling back to basic generation"
        )
        return _generate_basic_dm(company_name, recipient_handle, performance_metrics)


def _generate_basic_dm(
    company_name: str, recipient_handle: str, performance_metrics: Dict
) -> str:
    """Fallback basic DM generation without Claude"""
    likes = performance_metrics.get("likes", 0)
    views = performance_metrics.get("views", 0)
    amount = performance_metrics.get("amount_raised", 0)
    product_name = performance_metrics.get("product_name", "your product")

    # Generate contextual DM based on performance
    if likes < 50:
        engagement_comment = (
            "That's a solid start, but I think there's way more potential here."
        )
    elif likes < 200:
        engagement_comment = (
            "Good traction! There might be some untapped distribution channels though."
        )
    else:
        engagement_comment = (
            "Great launch momentum! Love the engagement you're getting."
        )

    message = f"""Hey {recipient_handle}! 👋

Saw that {company_name} just raised ${amount:,} - congrats! 🎉

I noticed your launch video got {likes} likes and {views:,} views. {engagement_comment}

I've helped similar founders increase their launch visibility through better distribution strategy. Would love to chat about what's working. No pressure – just a quick 15-min conversation.

Cheers"""

    return message


@router.post("/generate")
async def generate_dm_draft(
    company_id: int = Body(...),
    recipient_handle: str = Body(...),
    performance_context: dict = Body(...),
):
    """
    Generate a supportive DM draft for poorly performing launches.

    Uses Claude AI if available, otherwise falls back to template-based generation.

    Args:
        company_id: ID of the company
        recipient_handle: Twitter/X handle of recipient
        performance_context: Dict with 'likes', 'views', 'amount_raised', 'product_name', 'company_name'
    """
    company_name = performance_context.get("company_name", "your startup")

    # Generate message (with Claude if available)
    message = await generate_dm_with_claude(
        company_name, recipient_handle, performance_context
    )

    draft = {
        "id": len(drafts_db) + 1,
        "company_id": company_id,
        "recipient": recipient_handle,
        "draft_message": message,
        "performance_metrics": performance_context,
        "generated_at": datetime.now().isoformat(),
        "status": "draft",
        "sent": False,
    }

    drafts_db[draft["id"]] = draft

    return {
        "id": draft["id"],
        "company_id": company_id,
        "recipient": recipient_handle,
        "draft_message": message,
        "performance_metrics": performance_context,
        "generated_at": draft["generated_at"],
        "status": "draft",
        "note": "Review before sending. This is a suggestion only.",
    }


@router.post("/generate-for-underperformers")
async def generate_drafts_for_underperformers(
    company_id: int = Body(...),
    videos: List[Dict] = Body(...),
    threshold_likes: int = Body(default=100),
):
    """
    Generate DM drafts for all underperforming launch videos

    Args:
        company_id: ID of the company
        videos: List of video dicts with metrics and author info
        threshold_likes: Minimum likes to be considered "performing"

    Returns:
        List of generated drafts
    """
    drafts_created = []

    for video in videos:
        metrics = video.get("metrics", {})
        likes = metrics.get("likes", 0)
        author = metrics.get("author", "founder")

        # Only generate drafts for underperformers
        if likes < threshold_likes:
            draft_response = await generate_dm_draft(
                company_id,
                author,
                {
                    "company_name": video.get("company_name", "your startup"),
                    "product_name": video.get("product_name", "your product"),
                    "likes": likes,
                    "views": metrics.get("views", 0),
                    "amount_raised": video.get("amount_raised", 0),
                },
            )
            drafts_created.append(draft_response)

    return {
        "status": "success",
        "company_id": company_id,
        "drafts_generated": len(drafts_created),
        "threshold_likes": threshold_likes,
        "drafts": drafts_created,
    }


@router.get("/history/{company_id}")
async def get_draft_history(company_id: int):
    """Get all generated DM drafts for a company"""
    company_drafts = [d for d in drafts_db.values() if d["company_id"] == company_id]

    return {
        "company_id": company_id,
        "drafts": company_drafts,
        "total": len(company_drafts),
    }


@router.get("/{draft_id}")
async def get_draft(draft_id: int):
    """Get a specific draft"""
    if draft_id not in drafts_db:
        raise HTTPException(status_code=404, detail="Draft not found")

    return drafts_db[draft_id]


@router.put("/{draft_id}")
async def update_draft(
    draft_id: int, message_content: str = Body(...), status: Optional[str] = Body(None)
):
    """Update a draft's message content or status"""
    if draft_id not in drafts_db:
        raise HTTPException(status_code=404, detail="Draft not found")

    draft = drafts_db[draft_id]

    if message_content:
        draft["draft_message"] = message_content

    if status:
        draft["status"] = status

    return draft


@router.post("/{draft_id}/send")
async def mark_sent(draft_id: int):
    """Mark a draft as sent"""
    if draft_id not in drafts_db:
        raise HTTPException(status_code=404, detail="Draft not found")

    draft = drafts_db[draft_id]
    draft["sent"] = True
    draft["sent_at"] = datetime.now().isoformat()
    draft["status"] = "sent"

    return {"status": "success", "message": "Draft marked as sent", "draft": draft}
