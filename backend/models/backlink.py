"""
Backlink models
"""
from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey, Enum, Boolean
from sqlalchemy.sql import func
import enum
from backend.core.database import Base


class BacklinkType(str, enum.Enum):
    WEB2 = "web2"
    BLOG_COMMENT = "blog_comment"
    DIRECTORY = "directory"
    WIKI = "wiki"
    PRESS_RELEASE = "press_release"
    FORUM = "forum"
    SOCIAL_BOOKMARK = "social_bookmark"


class BacklinkStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    CREATED = "created"
    VERIFIED = "verified"
    FAILED = "failed"
    REMOVED = "removed"


class Backlink(Base):
    __tablename__ = "backlinks"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("backlink_campaigns.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Backlink details
    backlink_type = Column(Enum(BacklinkType), nullable=False)
    status = Column(Enum(BacklinkStatus), default=BacklinkStatus.PENDING)

    # URLs
    source_url = Column(String, nullable=False)  # Where the backlink is created
    target_url = Column(String, nullable=False)  # Your URL being linked to
    anchor_text = Column(String)

    # Platform info
    platform_name = Column(String)
    platform_da = Column(Integer)  # Domain Authority
    platform_pa = Column(Integer)  # Page Authority

    # Link attributes
    is_dofollow = Column(Boolean, default=True)
    is_indexed = Column(Boolean, default=False)

    # Content
    content_title = Column(String)
    content_body = Column(String)

    # Verification
    verified_at = Column(DateTime(timezone=True))
    last_checked_at = Column(DateTime(timezone=True))

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class BacklinkCampaign(Base):
    __tablename__ = "backlink_campaigns"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Campaign details
    name = Column(String, nullable=False)
    description = Column(String)
    target_url = Column(String, nullable=False)

    # Strategy
    backlink_types = Column(JSON)  # List of types to create
    tier_level = Column(Integer, default=1)  # Tier 1, 2, 3

    # Settings
    daily_limit = Column(Integer, default=10)
    anchor_texts = Column(JSON)

    # Statistics
    total_created = Column(Integer, default=0)
    total_verified = Column(Integer, default=0)
    total_failed = Column(Integer, default=0)

    # Status
    is_active = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_run_at = Column(DateTime(timezone=True))
