"""
Video Generation API Routes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from backend.services.video_generator import video_generator

router = APIRouter()


class Scene(BaseModel):
    description: str
    duration: float
    text: Optional[str] = ""


class VideoRequest(BaseModel):
    script: str
    scenes: List[Scene]
    duration: int = 30
    resolution: str = "1920x1080"
    style: str = "modern"
    add_subtitles: bool = True
    add_voiceover: bool = True


class TikTokReelRequest(BaseModel):
    topic: str
    hook: str
    call_to_action: str


class ProductAdRequest(BaseModel):
    product_name: str
    product_description: str
    key_features: List[str]
    duration: int = 30


@router.post("/create")
async def create_video(request: VideoRequest):
    """Create marketing video"""
    try:
        scenes_dict = [scene.dict() for scene in request.scenes]

        result = await video_generator.create_marketing_video(
            script=request.script,
            scenes=scenes_dict,
            duration=request.duration,
            resolution=request.resolution,
            style=request.style,
            add_subtitles=request.add_subtitles,
            add_voiceover=request.add_voiceover
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tiktok-reel")
async def create_tiktok_reel(request: TikTokReelRequest):
    """Create TikTok/Reel video"""
    try:
        result = await video_generator.create_tiktok_reel(
            topic=request.topic,
            hook=request.hook,
            call_to_action=request.call_to_action
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/product-ad")
async def create_product_ad(request: ProductAdRequest):
    """Create product advertisement video"""
    try:
        result = await video_generator.create_product_ad(
            product_name=request.product_name,
            product_description=request.product_description,
            key_features=request.key_features,
            duration=request.duration
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{video_id}")
async def get_video_status(video_id: str):
    """Get video generation status"""
    # Mock implementation
    return {
        "video_id": video_id,
        "status": "completed",
        "progress": 100
    }
