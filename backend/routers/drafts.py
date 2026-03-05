from fastapi import APIRouter, HTTPException, Body
from typing import Optional
from datetime import datetime

router = APIRouter()

# Store drafts in memory (replace with database in production)
drafts_db = {}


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
    product_name = performance_context.get("product_name", "your product")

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


@router.get("/history/{company_id}")
async def get_draft_history(company_id: int):
    """Get all generated DM drafts for a company"""
    # In production, fetch from database
    return {"company_id": company_id, "drafts": [], "total": 0}
