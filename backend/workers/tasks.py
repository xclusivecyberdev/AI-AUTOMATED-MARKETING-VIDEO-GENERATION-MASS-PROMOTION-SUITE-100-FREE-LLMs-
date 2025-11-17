"""
Celery background tasks
"""
from celery import Task
from loguru import logger
from typing import Dict, Any, List

from backend.workers.celery_app import celery_app
from backend.services.content_generator import content_generator
from backend.services.video_generator import video_generator
from backend.services.email_service import email_service
from backend.services.social_media_service import social_media_service
from backend.services.seo_service import seo_service
from backend.services.backlink_service import backlink_service


# Content Generation Tasks

@celery_app.task(name="backend.workers.tasks.generate_content_async")
def generate_content_async(
    product_info: str,
    content_type: str,
    **kwargs
) -> Dict[str, Any]:
    """Generate content asynchronously"""
    logger.info(f"Background task: Generating {content_type}")

    import asyncio
    result = asyncio.run(
        content_generator.generate_marketing_copy(
            product_info=product_info,
            content_type=content_type,
            **kwargs
        )
    )

    return result


@celery_app.task(name="backend.workers.tasks.generate_blog_post_async")
def generate_blog_post_async(
    topic: str,
    keywords: List[str],
    **kwargs
) -> Dict[str, Any]:
    """Generate blog post asynchronously"""
    logger.info(f"Background task: Generating blog post for {topic}")

    import asyncio
    result = asyncio.run(
        content_generator.generate_blog_post(
            topic=topic,
            keywords=keywords,
            **kwargs
        )
    )

    return result


# Video Generation Tasks

@celery_app.task(name="backend.workers.tasks.create_video_async", bind=True)
def create_video_async(
    self,
    script: str,
    scenes: List[Dict[str, Any]],
    **kwargs
) -> Dict[str, Any]:
    """Create video asynchronously"""
    logger.info(f"Background task: Creating video")

    try:
        # Update progress
        self.update_state(state='PROGRESS', meta={'progress': 10})

        import asyncio

        # Initialize video generator
        asyncio.run(video_generator.initialize())
        self.update_state(state='PROGRESS', meta={'progress': 30})

        # Generate video
        result = asyncio.run(
            video_generator.create_marketing_video(
                script=script,
                scenes=scenes,
                **kwargs
            )
        )

        self.update_state(state='PROGRESS', meta={'progress': 100})

        return result

    except Exception as e:
        logger.error(f"Video generation failed: {str(e)}")
        raise


# Email Tasks

@celery_app.task(name="backend.workers.tasks.send_bulk_email_async")
def send_bulk_email_async(
    campaign_id: int,
    recipients: List[Dict[str, str]],
    subject: str,
    html_content: str,
    **kwargs
) -> Dict[str, Any]:
    """Send bulk email asynchronously"""
    logger.info(f"Background task: Sending bulk email campaign {campaign_id}")

    import asyncio
    result = asyncio.run(
        email_service.send_bulk_campaign(
            campaign_id=campaign_id,
            recipients=recipients,
            subject=subject,
            html_content=html_content,
            **kwargs
        )
    )

    return result


# Social Media Tasks

@celery_app.task(name="backend.workers.tasks.post_to_social_async")
def post_to_social_async(
    platform: str,
    content: str,
    **kwargs
) -> Dict[str, Any]:
    """Post to social media asynchronously"""
    logger.info(f"Background task: Posting to {platform}")

    import asyncio
    result = asyncio.run(
        social_media_service.post_to_platform(
            platform=platform,
            content=content,
            **kwargs
        )
    )

    return result


@celery_app.task(name="backend.workers.tasks.check_scheduled_posts")
def check_scheduled_posts():
    """Check and publish scheduled social media posts"""
    logger.info("Checking scheduled posts...")

    import asyncio
    from datetime import datetime

    # Get posts scheduled for now (mock implementation)
    scheduled_posts = []

    for post in scheduled_posts:
        if post["scheduled_time"] <= datetime.now():
            asyncio.run(
                social_media_service.post_to_platform(
                    platform=post["platform"],
                    content=post["content"],
                    media_urls=post.get("media_urls")
                )
            )

    logger.info(f"Published {len(scheduled_posts)} scheduled posts")


# SEO Tasks

@celery_app.task(name="backend.workers.tasks.analyze_seo_async")
def analyze_seo_async(url: str, keyword: str = None) -> Dict[str, Any]:
    """Analyze SEO asynchronously"""
    logger.info(f"Background task: Analyzing SEO for {url}")

    import asyncio
    result = asyncio.run(
        seo_service.analyze_url(url=url, target_keyword=keyword)
    )

    return result


@celery_app.task(name="backend.workers.tasks.update_seo_rankings")
def update_seo_rankings():
    """Update SEO rankings for all tracked keywords"""
    logger.info("Updating SEO rankings...")

    import asyncio

    # Get tracked keywords (mock implementation)
    tracked_keywords = []

    for keyword_data in tracked_keywords:
        result = asyncio.run(
            seo_service.check_ranking(
                url=keyword_data["url"],
                keyword=keyword_data["keyword"]
            )
        )

        # Update database with new ranking
        logger.info(f"Updated ranking for {keyword_data['keyword']}: Position {result.get('position')}")

    logger.info(f"Updated {len(tracked_keywords)} keyword rankings")


# Backlink Tasks

@celery_app.task(name="backend.workers.tasks.run_backlink_campaign_async")
def run_backlink_campaign_async(
    target_url: str,
    anchor_texts: List[str],
    strategies: List[str],
    **kwargs
) -> Dict[str, Any]:
    """Run backlink campaign asynchronously"""
    logger.info(f"Background task: Running backlink campaign for {target_url}")

    import asyncio
    result = asyncio.run(
        backlink_service.run_backlink_campaign(
            target_url=target_url,
            anchor_texts=anchor_texts,
            strategies=strategies,
            **kwargs
        )
    )

    return result


@celery_app.task(name="backend.workers.tasks.verify_backlinks")
def verify_backlinks():
    """Verify all backlinks"""
    logger.info("Verifying backlinks...")

    import asyncio

    # Get backlinks to verify (mock implementation)
    backlinks = []

    if backlinks:
        result = asyncio.run(
            backlink_service.verify_backlinks(backlinks)
        )

        logger.info(f"Verified {result['verified']} out of {result['total']} backlinks")


# Analytics Tasks

@celery_app.task(name="backend.workers.tasks.generate_analytics_reports")
def generate_analytics_reports():
    """Generate daily analytics reports"""
    logger.info("Generating analytics reports...")

    # Mock implementation
    report_data = {
        "date": "2024-01-01",
        "content_generated": 10,
        "videos_created": 2,
        "emails_sent": 500,
        "social_posts": 20,
        "backlinks_created": 15
    }

    logger.info(f"Analytics report generated: {report_data}")

    return report_data


# Campaign Automation Tasks

@celery_app.task(name="backend.workers.tasks.run_full_campaign_async")
def run_full_campaign_async(campaign_config: Dict[str, Any]) -> Dict[str, Any]:
    """Run complete marketing campaign asynchronously"""
    logger.info(f"Background task: Running full campaign")

    results = {
        "campaign_id": campaign_config.get("id"),
        "content": [],
        "videos": [],
        "emails": [],
        "social_posts": [],
        "backlinks": []
    }

    import asyncio

    # Generate content
    if campaign_config.get("generate_content"):
        content = asyncio.run(
            content_generator.generate_marketing_copy(
                product_info=campaign_config["product_info"],
                content_type="blog_post"
            )
        )
        results["content"].append(content)

    # Create video
    if campaign_config.get("create_video"):
        video = asyncio.run(
            video_generator.create_product_ad(
                product_name=campaign_config["product_name"],
                product_description=campaign_config["product_description"],
                key_features=campaign_config.get("features", [])
            )
        )
        results["videos"].append(video)

    # Social media posts
    if campaign_config.get("social_platforms"):
        social = asyncio.run(
            social_media_service.create_multi_platform_campaign(
                product_info=campaign_config["product_info"],
                platforms=campaign_config["social_platforms"]
            )
        )
        results["social_posts"].append(social)

    # Backlinks
    if campaign_config.get("build_backlinks"):
        backlinks = asyncio.run(
            backlink_service.run_backlink_campaign(
                target_url=campaign_config["target_url"],
                anchor_texts=campaign_config.get("anchor_texts", []),
                strategies=["web2", "directory"]
            )
        )
        results["backlinks"].append(backlinks)

    logger.info(f"✅ Full campaign complete")

    return results
