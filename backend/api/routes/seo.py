"""
SEO & Backlink API Routes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
from typing import List, Optional

from backend.services.seo_service import seo_service
from backend.services.backlink_service import backlink_service

router = APIRouter()


class SEOAnalysisRequest(BaseModel):
    url: HttpUrl
    target_keyword: Optional[str] = None


class KeywordResearchRequest(BaseModel):
    seed_keyword: str
    count: int = 50


class CompetitorAnalysisRequest(BaseModel):
    keyword: str
    count: int = 10


class SEOContentRequest(BaseModel):
    keyword: str
    content_type: str = "blog_post"
    word_count: int = 1500


class RankingCheckRequest(BaseModel):
    url: HttpUrl
    keyword: str


class BacklinkCampaignRequest(BaseModel):
    target_url: HttpUrl
    anchor_texts: List[str]
    strategies: List[str]
    daily_limit: int = 10
    tier_level: int = 1


# SEO Routes

@router.post("/analyze")
async def analyze_seo(request: SEOAnalysisRequest):
    """Comprehensive SEO analysis"""
    try:
        result = await seo_service.analyze_url(
            url=str(request.url),
            target_keyword=request.target_keyword
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/keywords/research")
async def research_keywords(request: KeywordResearchRequest):
    """Research keywords"""
    try:
        result = await seo_service.keyword_research(
            seed_keyword=request.seed_keyword,
            count=request.count
        )
        return {"keywords": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/competitors/analyze")
async def analyze_competitors(request: CompetitorAnalysisRequest):
    """Analyze competitors"""
    try:
        result = await seo_service.competitor_analysis(
            keyword=request.keyword,
            count=request.count
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/content/generate")
async def generate_seo_content(request: SEOContentRequest):
    """Generate SEO-optimized content"""
    try:
        result = await seo_service.generate_seo_content(
            keyword=request.keyword,
            content_type=request.content_type,
            word_count=request.word_count
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ranking/check")
async def check_ranking(request: RankingCheckRequest):
    """Check keyword ranking"""
    try:
        result = await seo_service.check_ranking(
            url=str(request.url),
            keyword=request.keyword
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Backlink Routes

@router.post("/backlinks/campaign")
async def run_backlink_campaign(request: BacklinkCampaignRequest):
    """Run automated backlink campaign"""
    try:
        result = await backlink_service.run_backlink_campaign(
            target_url=str(request.target_url),
            anchor_texts=request.anchor_texts,
            strategies=request.strategies,
            daily_limit=request.daily_limit,
            tier_level=request.tier_level
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/backlinks/strategies")
async def get_backlink_strategies():
    """Get available backlink strategies"""
    return {
        "strategies": [
            "web2",
            "blog_comment",
            "directory",
            "wiki",
            "press_release",
            "forum",
            "social_bookmark"
        ]
    }
