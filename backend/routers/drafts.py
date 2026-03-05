from fastapi import APIRouter, HTTPException, Body
from typing import Optional
from datetime import datetime

router = APIRouter()


@router.post("/generate")
async def generate_dm_draft(
    company_id: int = Body(...),
    recipient_handle: str = Body(...),
    performance_context: dict = Body(...),
):
    """
    Generate a supportive DM draft for poorly performing launches.

    Args:
        company_id: ID of the company
        recipient_handle: Twitter/X handle of recipient
        performance_context: Dict with 'likes', 'views', 'amount_raised', 'product_name'
    """
    likes = performance_context.get("likes", 0)
    views = performance_context.get("views", 0)
    company_name = performance_context.get("company_name", "your startup")
    amount = performance_context.get("amount_raised", 0)

    # Generate contextual DM
    message = f"""Hey {recipient_handle}! 👋

Saw that {company_name} just raised ${amount:,} - congrats! 🎉

I noticed your launch video got {likes} likes and {views:,} views. That's a solid start, but I think there's way more potential here. 

I've helped similar founders 2-3x their launch traction through better distribution strategy. Would love to chat about what worked for them. No pressure – just a quick conversation.

Cheers"""

    return {
        "company_id": company_id,
        "recipient": recipient_handle,
        "draft_message": message,
        "performance_metrics": performance_context,
        "generated_at": datetime.now().isoformat(),
        "status": "draft",
        "note": "Review before sending. This is a suggestion only.",
    }


@router.get("/history/{company_id}")
async def get_draft_history(company_id: int):
    """Get all generated DM drafts for a company"""
    # In production, fetch from database
    return {"company_id": company_id, "drafts": [], "total": 0}
