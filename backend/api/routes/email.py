"""
Email Marketing API Routes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from typing import List, Dict, Any, Optional

from backend.services.email_service import email_service

router = APIRouter()


class Recipient(BaseModel):
    email: EmailStr
    name: Optional[str] = ""
    custom_fields: Optional[Dict[str, Any]] = {}


class BulkCampaignRequest(BaseModel):
    campaign_id: int
    recipients: List[Recipient]
    subject: str
    html_content: str
    text_content: Optional[str] = None
    track_opens: bool = True
    track_clicks: bool = True


class NewsletterRequest(BaseModel):
    subject: str
    content: str
    recipients: List[EmailStr]


class WelcomeSequenceRequest(BaseModel):
    email: EmailStr
    name: str
    sequence_name: str = "default"


@router.post("/campaign/bulk")
async def send_bulk_campaign(request: BulkCampaignRequest):
    """Send bulk email campaign"""
    try:
        recipients_dict = [r.dict() for r in request.recipients]

        result = await email_service.send_bulk_campaign(
            campaign_id=request.campaign_id,
            recipients=recipients_dict,
            subject=request.subject,
            html_content=request.html_content,
            text_content=request.text_content,
            track_opens=request.track_opens,
            track_clicks=request.track_clicks
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/newsletter")
async def send_newsletter(request: NewsletterRequest):
    """Send newsletter"""
    try:
        result = await email_service.send_newsletter(
            subject=request.subject,
            content=request.content,
            recipients=request.recipients
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/welcome-sequence")
async def send_welcome_sequence(request: WelcomeSequenceRequest):
    """Send automated welcome email sequence"""
    try:
        result = await email_service.send_welcome_sequence(
            email=request.email,
            name=request.name,
            sequence_name=request.sequence_name
        )
        return {"status": "success", "email": request.email}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/{campaign_id}")
async def get_campaign_stats(campaign_id: int):
    """Get email campaign statistics"""
    # Mock implementation
    return {
        "campaign_id": campaign_id,
        "sent": 1000,
        "delivered": 980,
        "opened": 450,
        "clicked": 120,
        "bounced": 20,
        "open_rate": 45.9,
        "click_rate": 12.2
    }
