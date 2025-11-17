"""
Backlink Automation Service
Automated backlink building with multiple strategies
"""
from typing import Dict, Any, List, Optional
from loguru import logger
import asyncio
import random
from datetime import datetime
import httpx
from bs4 import BeautifulSoup

from backend.services.content_generator import content_generator
from backend.core.config import settings


class BacklinkService:
    """
    Automated backlink building service
    Supports Web 2.0, blog comments, directories, wikis, press releases
    """

    def __init__(self):
        self.http_client = httpx.AsyncClient(timeout=30.0)
        self.daily_created = 0
        self.platforms = {
            "web2": self._load_web2_platforms(),
            "blog_comment": self._load_blog_comment_sites(),
            "directory": self._load_directories(),
            "wiki": self._load_wiki_sites(),
            "press_release": self._load_press_release_sites(),
            "forum": self._load_forum_sites(),
            "social_bookmark": self._load_social_bookmarks()
        }

    async def run_backlink_campaign(
        self,
        target_url: str,
        anchor_texts: List[str],
        strategies: List[str],
        daily_limit: int = 10,
        tier_level: int = 1,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Run automated backlink building campaign

        Args:
            target_url: URL to build backlinks to
            anchor_texts: List of anchor text variations
            strategies: List of backlink strategies to use
            daily_limit: Maximum backlinks per day
            tier_level: Tier 1 (direct), Tier 2 (to Tier 1), Tier 3 (to Tier 2)

        Returns:
            Campaign results
        """
        logger.info(f"Starting backlink campaign for {target_url}")

        results = {
            "target_url": target_url,
            "total_created": 0,
            "total_failed": 0,
            "backlinks": [],
            "by_type": {}
        }

        # Check daily limit
        if self.daily_created >= settings.BACKLINK_DAILY_LIMIT:
            logger.warning("Daily backlink limit reached")
            return results

        # Execute each strategy
        for strategy in strategies:
            if self.daily_created >= daily_limit:
                break

            logger.info(f"Executing strategy: {strategy}")

            strategy_results = await self._execute_strategy(
                strategy=strategy,
                target_url=target_url,
                anchor_texts=anchor_texts,
                tier_level=tier_level
            )

            results["by_type"][strategy] = strategy_results
            results["total_created"] += strategy_results["created"]
            results["total_failed"] += strategy_results["failed"]
            results["backlinks"].extend(strategy_results["backlinks"])

            # Random delay between strategies
            delay = random.randint(settings.BACKLINK_DELAY_MIN, settings.BACKLINK_DELAY_MAX)
            await asyncio.sleep(delay)

        logger.info(f"✅ Campaign complete. Created: {results['total_created']}, Failed: {results['total_failed']}")

        return results

    async def create_web2_backlinks(
        self,
        target_url: str,
        anchor_text: str,
        count: int = 5,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Create Web 2.0 backlinks

        Platforms: Blogger, WordPress.com, Tumblr, Medium, etc.
        """
        logger.info(f"Creating {count} Web 2.0 backlinks")

        backlinks = []
        platforms = self.platforms["web2"][:count]

        for platform in platforms:
            try:
                # Generate content for the Web 2.0 post
                content = await content_generator.generate_blog_post(
                    topic=f"Article about {anchor_text}",
                    keywords=[anchor_text],
                    word_count=800
                )

                # Insert backlink into content
                content_with_link = await self._insert_backlink(
                    content["content"],
                    target_url,
                    anchor_text
                )

                # Post to Web 2.0 platform (mock implementation)
                result = await self._post_to_web2(
                    platform=platform,
                    title=content["title"],
                    content=content_with_link
                )

                if result["success"]:
                    backlinks.append({
                        "type": "web2",
                        "platform": platform["name"],
                        "source_url": result["url"],
                        "target_url": target_url,
                        "anchor_text": anchor_text,
                        "status": "created",
                        "created_at": datetime.now().isoformat()
                    })
                    self.daily_created += 1

                # Delay between posts
                await asyncio.sleep(random.randint(60, 180))

            except Exception as e:
                logger.error(f"Failed to create Web 2.0 backlink on {platform['name']}: {str(e)}")

        return backlinks

    async def create_blog_comment_backlinks(
        self,
        target_url: str,
        anchor_text: str,
        count: int = 10,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Create blog comment backlinks

        Find relevant blogs and post quality comments with backlinks
        """
        logger.info(f"Creating {count} blog comment backlinks")

        backlinks = []

        # Find relevant blogs
        blogs = await self._find_relevant_blogs(anchor_text, count)

        for blog in blogs:
            try:
                # Generate contextual comment
                comment = await self._generate_blog_comment(blog["title"], anchor_text)

                # Post comment (mock implementation)
                result = await self._post_blog_comment(
                    blog_url=blog["url"],
                    comment_text=comment,
                    author_name="Marketing Suite User",
                    author_url=target_url
                )

                if result["success"]:
                    backlinks.append({
                        "type": "blog_comment",
                        "source_url": blog["url"],
                        "target_url": target_url,
                        "anchor_text": anchor_text,
                        "status": "created",
                        "created_at": datetime.now().isoformat()
                    })
                    self.daily_created += 1

                # Delay
                await asyncio.sleep(random.randint(30, 90))

            except Exception as e:
                logger.error(f"Failed to create blog comment: {str(e)}")

        return backlinks

    async def submit_to_directories(
        self,
        target_url: str,
        title: str,
        description: str,
        category: str,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Submit to web directories
        """
        logger.info("Submitting to web directories")

        backlinks = []
        directories = self.platforms["directory"]

        for directory in directories:
            try:
                # Submit to directory (mock implementation)
                result = await self._submit_to_directory(
                    directory=directory,
                    url=target_url,
                    title=title,
                    description=description,
                    category=category
                )

                if result["success"]:
                    backlinks.append({
                        "type": "directory",
                        "platform": directory["name"],
                        "source_url": directory["url"],
                        "target_url": target_url,
                        "status": "pending_approval",
                        "created_at": datetime.now().isoformat()
                    })
                    self.daily_created += 1

                await asyncio.sleep(random.randint(120, 300))

            except Exception as e:
                logger.error(f"Failed directory submission to {directory['name']}: {str(e)}")

        return backlinks

    async def create_wiki_backlinks(
        self,
        target_url: str,
        topic: str,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Create backlinks on wiki sites
        """
        logger.info("Creating wiki backlinks")

        backlinks = []
        wikis = self.platforms["wiki"]

        for wiki in wikis:
            try:
                # Generate wiki article
                content = await content_generator.generate_blog_post(
                    topic=topic,
                    keywords=[topic],
                    word_count=500,
                    tone="encyclopedic"
                )

                # Post to wiki (mock implementation)
                result = await self._post_to_wiki(
                    wiki=wiki,
                    title=topic,
                    content=content["content"],
                    references=[target_url]
                )

                if result["success"]:
                    backlinks.append({
                        "type": "wiki",
                        "platform": wiki["name"],
                        "source_url": result["url"],
                        "target_url": target_url,
                        "status": "created",
                        "created_at": datetime.now().isoformat()
                    })
                    self.daily_created += 1

                await asyncio.sleep(random.randint(180, 360))

            except Exception as e:
                logger.error(f"Failed wiki creation: {str(e)}")

        return backlinks

    async def distribute_press_release(
        self,
        title: str,
        content: str,
        target_url: str,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Distribute press release to PR sites
        """
        logger.info("Distributing press release")

        backlinks = []
        pr_sites = self.platforms["press_release"]

        for site in pr_sites:
            try:
                # Submit press release (mock implementation)
                result = await self._submit_press_release(
                    site=site,
                    title=title,
                    content=content,
                    url=target_url
                )

                if result["success"]:
                    backlinks.append({
                        "type": "press_release",
                        "platform": site["name"],
                        "source_url": result["url"],
                        "target_url": target_url,
                        "status": "published",
                        "created_at": datetime.now().isoformat()
                    })
                    self.daily_created += 1

                await asyncio.sleep(random.randint(300, 600))

            except Exception as e:
                logger.error(f"Failed PR distribution: {str(e)}")

        return backlinks

    async def verify_backlinks(
        self,
        backlinks: List[Dict[str, Any]],
        **kwargs
    ) -> Dict[str, Any]:
        """
        Verify that backlinks are live and indexed
        """
        logger.info(f"Verifying {len(backlinks)} backlinks")

        results = {
            "total": len(backlinks),
            "verified": 0,
            "failed": 0,
            "indexed": 0
        }

        for backlink in backlinks:
            try:
                # Check if backlink exists
                is_live = await self._check_backlink_exists(
                    backlink["source_url"],
                    backlink["target_url"]
                )

                if is_live:
                    results["verified"] += 1

                    # Check if indexed
                    is_indexed = await self._check_indexed(backlink["source_url"])
                    if is_indexed:
                        results["indexed"] += 1
                else:
                    results["failed"] += 1

                await asyncio.sleep(5)

            except Exception as e:
                logger.error(f"Verification failed: {str(e)}")
                results["failed"] += 1

        logger.info(f"✅ Verification complete. Verified: {results['verified']}, Indexed: {results['indexed']}")

        return results

    # Helper methods

    async def _execute_strategy(
        self,
        strategy: str,
        target_url: str,
        anchor_texts: List[str],
        tier_level: int
    ) -> Dict[str, Any]:
        """Execute a specific backlink strategy"""

        anchor_text = random.choice(anchor_texts)

        results = {
            "strategy": strategy,
            "created": 0,
            "failed": 0,
            "backlinks": []
        }

        try:
            if strategy == "web2":
                backlinks = await self.create_web2_backlinks(target_url, anchor_text, count=3)
            elif strategy == "blog_comment":
                backlinks = await self.create_blog_comment_backlinks(target_url, anchor_text, count=5)
            elif strategy == "directory":
                backlinks = await self.submit_to_directories(
                    target_url,
                    title=anchor_text,
                    description=f"Quality resource about {anchor_text}",
                    category="General"
                )
            elif strategy == "wiki":
                backlinks = await self.create_wiki_backlinks(target_url, anchor_text)
            else:
                backlinks = []

            results["backlinks"] = backlinks
            results["created"] = len(backlinks)

        except Exception as e:
            logger.error(f"Strategy {strategy} failed: {str(e)}")
            results["failed"] = 1

        return results

    async def _insert_backlink(
        self,
        content: str,
        target_url: str,
        anchor_text: str
    ) -> str:
        """Insert backlink into content naturally"""

        # Find a good place to insert (middle of content)
        paragraphs = content.split('\n\n')
        if len(paragraphs) > 2:
            middle_idx = len(paragraphs) // 2
            link = f'<a href="{target_url}">{anchor_text}</a>'
            paragraphs[middle_idx] += f' Learn more about {link}.'
            return '\n\n'.join(paragraphs)

        return content + f'\n\n<a href="{target_url}">{anchor_text}</a>'

    async def _generate_blog_comment(self, blog_title: str, topic: str) -> str:
        """Generate contextual blog comment"""

        system_prompt = "You are writing a helpful blog comment. Be genuine, add value, and avoid spam."

        user_prompt = f"""Write a helpful comment for a blog post titled: "{blog_title}"
Topic: {topic}

Keep it natural, insightful, and 2-3 sentences. Add genuine value to the discussion."""

        from backend.services.llm_manager import llm_manager

        formatted_prompt = llm_manager.format_prompt(system_prompt, user_prompt)

        comment = await llm_manager.generate(
            formatted_prompt,
            max_tokens=150,
            temperature=0.8
        )

        return comment.strip()

    async def _find_relevant_blogs(self, keyword: str, count: int) -> List[Dict[str, Any]]:
        """Find blogs relevant to keyword (mock)"""
        return [
            {
                "url": f"https://blog{i}.example.com/{keyword.replace(' ', '-')}",
                "title": f"Blog Post About {keyword}",
                "da": random.randint(20, 60)
            }
            for i in range(count)
        ]

    async def _check_backlink_exists(self, source_url: str, target_url: str) -> bool:
        """Check if backlink exists on source page"""
        try:
            response = await self.http_client.get(source_url)
            return target_url in response.text
        except:
            return False

    async def _check_indexed(self, url: str) -> bool:
        """Check if URL is indexed by Google (mock)"""
        # Mock implementation
        return random.choice([True, False])

    # Platform-specific methods (mock implementations)

    async def _post_to_web2(self, platform: Dict, title: str, content: str) -> Dict[str, Any]:
        """Post to Web 2.0 platform"""
        logger.debug(f"Posting to {platform['name']}")
        return {
            "success": True,
            "url": f"{platform['url']}/post/{hash(title) % 10000}"
        }

    async def _post_blog_comment(
        self,
        blog_url: str,
        comment_text: str,
        author_name: str,
        author_url: str
    ) -> Dict[str, Any]:
        """Post blog comment"""
        logger.debug(f"Commenting on {blog_url}")
        return {"success": True}

    async def _submit_to_directory(
        self,
        directory: Dict,
        url: str,
        title: str,
        description: str,
        category: str
    ) -> Dict[str, Any]:
        """Submit to directory"""
        logger.debug(f"Submitting to {directory['name']}")
        return {"success": True}

    async def _post_to_wiki(
        self,
        wiki: Dict,
        title: str,
        content: str,
        references: List[str]
    ) -> Dict[str, Any]:
        """Post to wiki"""
        logger.debug(f"Posting to {wiki['name']}")
        return {
            "success": True,
            "url": f"{wiki['url']}/wiki/{title.replace(' ', '_')}"
        }

    async def _submit_press_release(
        self,
        site: Dict,
        title: str,
        content: str,
        url: str
    ) -> Dict[str, Any]:
        """Submit press release"""
        logger.debug(f"Submitting PR to {site['name']}")
        return {
            "success": True,
            "url": f"{site['url']}/pr/{hash(title) % 10000}"
        }

    # Platform databases (mock data)

    def _load_web2_platforms(self) -> List[Dict[str, Any]]:
        """Load Web 2.0 platforms"""
        return [
            {"name": "Blogger", "url": "https://blogger.com", "da": 100},
            {"name": "WordPress.com", "url": "https://wordpress.com", "da": 100},
            {"name": "Tumblr", "url": "https://tumblr.com", "da": 99},
            {"name": "Medium", "url": "https://medium.com", "da": 96},
            {"name": "Weebly", "url": "https://weebly.com", "da": 94}
        ]

    def _load_blog_comment_sites(self) -> List[Dict[str, Any]]:
        """Load blog comment sites"""
        return []

    def _load_directories(self) -> List[Dict[str, Any]]:
        """Load web directories"""
        return [
            {"name": "DMOZ Alternative", "url": "https://directory.example.com", "da": 50},
            {"name": "Business Directory", "url": "https://business-dir.example.com", "da": 45}
        ]

    def _load_wiki_sites(self) -> List[Dict[str, Any]]:
        """Load wiki sites"""
        return [
            {"name": "Wikia", "url": "https://wikia.com", "da": 85},
            {"name": "Fandom", "url": "https://fandom.com", "da": 92}
        ]

    def _load_press_release_sites(self) -> List[Dict[str, Any]]:
        """Load press release sites"""
        return [
            {"name": "PR Free", "url": "https://prfree.example.com", "da": 60},
            {"name": "Press Release Point", "url": "https://prpoint.example.com", "da": 55}
        ]

    def _load_forum_sites(self) -> List[Dict[str, Any]]:
        """Load forum sites"""
        return []

    def _load_social_bookmarks(self) -> List[Dict[str, Any]]:
        """Load social bookmark sites"""
        return []


# Global instance
backlink_service = BacklinkService()
