"""
Social Media API Routes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from backend.services.social_media_service import social_media_service

router = APIRouter()


class PostRequest(BaseModel):
    platform: str
    content: str
    media_urls: Optional[List[str]] = None
    hashtags: Optional[List[str]] = None
    scheduled_time: Optional[datetime] = None


class MultiPlatformRequest(BaseModel):
    product_info: str
    platforms: List[str]
    auto_optimize: bool = True


class AutoReplyRequest(BaseModel):
    platform: str
    post_id: str
    enable_ai_replies: bool = True


@router.post("/post")
async def post_to_platform(request: PostRequest):
    """Post to social media platform"""
    try:
        result = await social_media_service.post_to_platform(
            platform=request.platform,
            content=request.content,
            media_urls=request.media_urls,
            hashtags=request.hashtags,
            scheduled_time=request.scheduled_time
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/multi-platform")
async def create_multi_platform_campaign(request: MultiPlatformRequest):
    """Create posts for multiple platforms"""
    try:
        result = await social_media_service.create_multi_platform_campaign(
            product_info=request.product_info,
            platforms=request.platforms,
            auto_optimize=request.auto_optimize
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auto-reply")
async def auto_reply_comments(request: AutoReplyRequest):
    """Auto-reply to comments"""
    try:
        result = await social_media_service.auto_reply_to_comments(
            platform=request.platform,
            post_id=request.post_id,
            enable_ai_replies=request.enable_ai_replies
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/engagement/{platform}/{post_id}")
async def track_engagement(platform: str, post_id: str):
    """Track post engagement"""
    try:
        result = await social_media_service.track_engagement(
            platform=platform,
            post_id=post_id
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/platforms")
async def get_supported_platforms():
    """Get supported social media platforms"""
    return {
        "platforms": [
            "facebook",
            "instagram",
            "twitter",
            "linkedin",
            "tiktok",
            "youtube"
        ]
    }
