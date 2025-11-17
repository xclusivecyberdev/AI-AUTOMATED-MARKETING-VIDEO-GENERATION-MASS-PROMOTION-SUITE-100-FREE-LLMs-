"""
Video model
"""
from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey, Enum, Float
from sqlalchemy.sql import func
import enum
from backend.core.database import Base


class VideoStatus(str, enum.Enum):
    QUEUED = "queued"
    GENERATING = "generating"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class VideoStyle(str, enum.Enum):
    MODERN = "modern"
    MINIMAL = "minimal"
    DYNAMIC = "dynamic"
    CORPORATE = "corporate"
    CREATIVE = "creative"


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Video details
    title = Column(String, nullable=False)
    description = Column(String)
    status = Column(Enum(VideoStatus), default=VideoStatus.QUEUED)
    style = Column(Enum(VideoStyle), default=VideoStyle.MODERN)

    # Files
    video_path = Column(String)
    thumbnail_path = Column(String)

    # Specifications
    duration = Column(Float)  # in seconds
    resolution = Column(String)
    fps = Column(Integer)
    format = Column(String)

    # Content
    script = Column(String)
    voiceover_text = Column(String)
    audio_path = Column(String)

    # Generation details
    generation_params = Column(JSON)
    scenes = Column(JSON)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))
