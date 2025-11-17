"""
Content Generation API Routes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

from backend.services.content_generator import content_generator

router = APIRouter()


class ContentRequest(BaseModel):
    product_info: str
    content_type: str
    target_audience: Optional[str] = None
    tone: str = "professional"
    length: str = "medium"
    additional_context: Optional[str] = None


class BlogPostRequest(BaseModel):
    topic: str
    keywords: List[str]
    word_count: int = 1500
    tone: str = "informative"


class AdCopyRequest(BaseModel):
    product_info: str
    platform: str
    objective: str = "conversions"


class SocialPostRequest(BaseModel):
    content: str
    platform: str
    include_hashtags: bool = True
    include_cta: bool = True


@router.post("/generate")
async def generate_content(request: ContentRequest):
    """Generate marketing content"""
    try:
        result = await content_generator.generate_marketing_copy(
            product_info=request.product_info,
            content_type=request.content_type,
            target_audience=request.target_audience,
            tone=request.tone,
            length=request.length,
            additional_context=request.additional_context
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/blog-post")
async def generate_blog_post(request: BlogPostRequest):
    """Generate SEO-optimized blog post"""
    try:
        result = await content_generator.generate_blog_post(
            topic=request.topic,
            keywords=request.keywords,
            word_count=request.word_count,
            tone=request.tone
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ad-copy")
async def generate_ad_copy(request: AdCopyRequest):
    """Generate platform-specific ad copy"""
    try:
        result = await content_generator.generate_ad_copy(
            product_info=request.product_info,
            platform=request.platform,
            objective=request.objective
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/social-post")
async def generate_social_post(request: SocialPostRequest):
    """Generate social media post"""
    try:
        result = await content_generator.generate_social_post(
            content=request.content,
            platform=request.platform,
            include_hashtags=request.include_hashtags,
            include_cta=request.include_cta
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
