"""
Email campaign models
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Enum, Boolean
from sqlalchemy.sql import func
import enum
from backend.core.database import Base


class EmailCampaignStatus(str, enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    SENDING = "sending"
    SENT = "sent"
    PAUSED = "paused"
    FAILED = "failed"


class EmailCampaign(Base):
    __tablename__ = "email_campaigns"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Campaign details
    name = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    status = Column(Enum(EmailCampaignStatus), default=EmailCampaignStatus.DRAFT)

    # Email content
    template_id = Column(Integer, ForeignKey("email_templates.id"))
    html_content = Column(Text)
    text_content = Column(Text)

    # Settings
    from_email = Column(String)
    from_name = Column(String)
    reply_to = Column(String)

    # Segmentation
    segment_criteria = Column(JSON)

    # Scheduling
    scheduled_at = Column(DateTime(timezone=True))
    send_time_optimization = Column(Boolean, default=False)

    # Statistics
    total_recipients = Column(Integer, default=0)
    sent_count = Column(Integer, default=0)
    delivered_count = Column(Integer, default=0)
    opened_count = Column(Integer, default=0)
    clicked_count = Column(Integer, default=0)
    bounced_count = Column(Integer, default=0)
    unsubscribed_count = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    sent_at = Column(DateTime(timezone=True))


class EmailTemplate(Base):
    __tablename__ = "email_templates"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    name = Column(String, nullable=False)
    description = Column(String)
    html_template = Column(Text, nullable=False)
    text_template = Column(Text)

    # Template variables
    variables = Column(JSON)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class EmailRecipient(Base):
    __tablename__ = "email_recipients"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("email_campaigns.id"), nullable=False)

    email = Column(String, nullable=False)
    name = Column(String)

    # Status
    sent = Column(Boolean, default=False)
    delivered = Column(Boolean, default=False)
    opened = Column(Boolean, default=False)
    clicked = Column(Boolean, default=False)
    bounced = Column(Boolean, default=False)
    unsubscribed = Column(Boolean, default=False)

    # Tracking
    sent_at = Column(DateTime(timezone=True))
    opened_at = Column(DateTime(timezone=True))
    clicked_at = Column(DateTime(timezone=True))

    # Personalization
    custom_fields = Column(JSON)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
