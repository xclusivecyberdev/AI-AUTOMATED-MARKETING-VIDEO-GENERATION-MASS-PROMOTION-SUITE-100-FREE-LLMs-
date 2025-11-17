"""
Content model
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Enum
from sqlalchemy.sql import func
import enum
from backend.core.database import Base


class ContentType(str, enum.Enum):
    BLOG_POST = "blog_post"
    SOCIAL_POST = "social_post"
    EMAIL = "email"
    AD_COPY = "ad_copy"
    PRODUCT_DESCRIPTION = "product_description"
    LANDING_PAGE = "landing_page"
    VIDEO_SCRIPT = "video_script"
    YOUTUBE_SCRIPT = "youtube_script"


class ContentStatus(str, enum.Enum):
    GENERATING = "generating"
    GENERATED = "generated"
    APPROVED = "approved"
    PUBLISHED = "published"
    FAILED = "failed"


class Content(Base):
    __tablename__ = "contents"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Content details
    content_type = Column(Enum(ContentType), nullable=False)
    title = Column(String)
    body = Column(Text)
    status = Column(Enum(ContentStatus), default=ContentStatus.GENERATING)

    # Metadata
    metadata = Column(JSON)
    keywords = Column(JSON)
    hashtags = Column(JSON)

    # SEO
    seo_score = Column(Integer)
    readability_score = Column(Integer)

    # Generation details
    llm_model = Column(String)
    generation_params = Column(JSON)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
