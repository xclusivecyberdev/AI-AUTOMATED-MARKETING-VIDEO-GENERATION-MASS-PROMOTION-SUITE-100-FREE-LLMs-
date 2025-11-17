"""
SEO and keyword models
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Float
from sqlalchemy.sql import func
from backend.core.database import Base


class SEOKeyword(Base):
    __tablename__ = "seo_keywords"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Keyword details
    keyword = Column(String, nullable=False, index=True)
    search_volume = Column(Integer)
    competition = Column(Float)
    cpc = Column(Float)
    difficulty = Column(Integer)

    # Ranking
    current_position = Column(Integer)
    best_position = Column(Integer)
    target_position = Column(Integer, default=1)

    # URL tracking
    target_url = Column(String)
    current_url = Column(String)

    # Historical data
    ranking_history = Column(JSON)

    # Related keywords
    related_keywords = Column(JSON)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_checked_at = Column(DateTime(timezone=True))


class SEOAnalysis(Base):
    __tablename__ = "seo_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    keyword_id = Column(Integer, ForeignKey("seo_keywords.id"))

    # URL being analyzed
    url = Column(String, nullable=False)

    # On-page SEO scores
    overall_score = Column(Integer)
    title_score = Column(Integer)
    meta_description_score = Column(Integer)
    content_score = Column(Integer)
    keyword_usage_score = Column(Integer)
    internal_links_score = Column(Integer)
    image_optimization_score = Column(Integer)

    # Technical SEO
    page_speed_score = Column(Integer)
    mobile_friendly_score = Column(Integer)
    schema_markup_score = Column(Integer)

    # Content analysis
    word_count = Column(Integer)
    keyword_density = Column(Float)
    readability_score = Column(Integer)

    # Recommendations
    recommendations = Column(JSON)

    # Competitor analysis
    competitor_data = Column(JSON)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
