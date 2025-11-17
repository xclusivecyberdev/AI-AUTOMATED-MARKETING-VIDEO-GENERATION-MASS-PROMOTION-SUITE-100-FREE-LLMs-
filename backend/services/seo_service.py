"""
SEO Service
Keyword research, SERP analysis, on-page SEO optimization
"""
from typing import Dict, Any, List, Optional
from loguru import logger
import asyncio
from datetime import datetime
import re
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

from backend.services.content_generator import content_generator


class SEOService:
    """
    Complete SEO analysis and optimization service
    """

    def __init__(self):
        self.http_client = httpx.AsyncClient(timeout=30.0)

    async def analyze_url(
        self,
        url: str,
        target_keyword: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Comprehensive SEO analysis of a URL

        Args:
            url: URL to analyze
            target_keyword: Primary keyword to optimize for

        Returns:
            Complete SEO analysis report
        """
        logger.info(f"Analyzing SEO for: {url}")

        # Fetch page content
        try:
            response = await self.http_client.get(url)
            html = response.text
            soup = BeautifulSoup(html, 'html.parser')
        except Exception as e:
            logger.error(f"Failed to fetch URL: {str(e)}")
            return {"error": f"Failed to fetch URL: {str(e)}"}

        # Perform analysis
        analysis = {
            "url": url,
            "target_keyword": target_keyword,
            "timestamp": datetime.now().isoformat(),
            "title": await self._analyze_title(soup, target_keyword),
            "meta_description": await self._analyze_meta_description(soup, target_keyword),
            "headings": await self._analyze_headings(soup),
            "content": await self._analyze_content(soup, target_keyword),
            "images": await self._analyze_images(soup),
            "links": await self._analyze_links(soup, url),
            "technical": await self._analyze_technical(soup, url),
            "mobile": await self._analyze_mobile(soup),
            "overall_score": 0,
            "recommendations": []
        }

        # Calculate overall score
        analysis["overall_score"] = await self._calculate_seo_score(analysis)

        # Generate recommendations
        analysis["recommendations"] = await self._generate_recommendations(analysis)

        logger.info(f"✅ SEO analysis complete. Score: {analysis['overall_score']}/100")

        return analysis

    async def keyword_research(
        self,
        seed_keyword: str,
        count: int = 50,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Research keywords related to seed keyword

        Args:
            seed_keyword: Starting keyword
            count: Number of keywords to return

        Returns:
            List of keyword suggestions with metrics
        """
        logger.info(f"Researching keywords for: {seed_keyword}")

        keywords = []

        # Generate variations
        variations = await self._generate_keyword_variations(seed_keyword)

        # Mock keyword data (would use actual SEO APIs in production)
        for variation in variations[:count]:
            keyword_data = {
                "keyword": variation,
                "search_volume": await self._estimate_search_volume(variation),
                "competition": await self._estimate_competition(variation),
                "cpc": await self._estimate_cpc(variation),
                "difficulty": await self._estimate_difficulty(variation),
                "trend": "stable"
            }
            keywords.append(keyword_data)

        # Sort by search volume
        keywords.sort(key=lambda x: x["search_volume"], reverse=True)

        logger.info(f"✅ Found {len(keywords)} keyword opportunities")

        return keywords

    async def competitor_analysis(
        self,
        keyword: str,
        count: int = 10,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Analyze top competitors for a keyword

        Args:
            keyword: Keyword to analyze
            count: Number of competitors to analyze

        Returns:
            Competitor analysis data
        """
        logger.info(f"Analyzing competitors for: {keyword}")

        # Mock SERP results (would use actual search API)
        competitors = await self._fetch_serp_results(keyword, count)

        analysis = {
            "keyword": keyword,
            "total_results": len(competitors),
            "competitors": [],
            "average_word_count": 0,
            "common_topics": [],
            "content_gaps": []
        }

        total_words = 0

        for idx, competitor in enumerate(competitors):
            try:
                # Analyze competitor page
                comp_analysis = await self.analyze_url(competitor["url"], keyword)

                competitor_data = {
                    "position": idx + 1,
                    "url": competitor["url"],
                    "title": comp_analysis.get("title", {}).get("text", ""),
                    "word_count": comp_analysis.get("content", {}).get("word_count", 0),
                    "domain_authority": await self._estimate_domain_authority(competitor["url"]),
                    "backlinks": await self._estimate_backlinks(competitor["url"]),
                    "seo_score": comp_analysis.get("overall_score", 0)
                }

                analysis["competitors"].append(competitor_data)
                total_words += competitor_data["word_count"]

            except Exception as e:
                logger.error(f"Failed to analyze competitor: {str(e)}")

        # Calculate averages
        if competitors:
            analysis["average_word_count"] = total_words // len(competitors)

        # Identify content gaps
        analysis["content_gaps"] = await self._identify_content_gaps(analysis["competitors"])

        logger.info(f"✅ Competitor analysis complete. Analyzed {len(analysis['competitors'])} competitors")

        return analysis

    async def generate_seo_content(
        self,
        keyword: str,
        content_type: str = "blog_post",
        word_count: int = 1500,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate SEO-optimized content

        Args:
            keyword: Primary keyword
            content_type: Type of content
            word_count: Target word count

        Returns:
            Generated SEO content
        """
        logger.info(f"Generating SEO content for: {keyword}")

        # Research related keywords
        related_keywords = await self.keyword_research(keyword, count=10)
        keywords_list = [kw["keyword"] for kw in related_keywords[:5]]

        # Generate content
        content = await content_generator.generate_blog_post(
            topic=keyword,
            keywords=keywords_list,
            word_count=word_count,
            tone="informative"
        )

        # Optimize content
        optimized = await self._optimize_content(content, keyword, keywords_list)

        return optimized

    async def check_ranking(
        self,
        url: str,
        keyword: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Check ranking position for URL and keyword

        Args:
            url: URL to check
            keyword: Keyword to check ranking for

        Returns:
            Ranking information
        """
        logger.info(f"Checking ranking for {url} - keyword: {keyword}")

        # Mock implementation (would use actual search API)
        results = await self._fetch_serp_results(keyword, 100)

        position = None
        for idx, result in enumerate(results):
            if urlparse(result["url"]).netloc == urlparse(url).netloc:
                position = idx + 1
                break

        return {
            "url": url,
            "keyword": keyword,
            "position": position,
            "page": (position // 10) + 1 if position else None,
            "timestamp": datetime.now().isoformat(),
            "found": position is not None
        }

    async def _analyze_title(
        self,
        soup: BeautifulSoup,
        keyword: Optional[str]
    ) -> Dict[str, Any]:
        """Analyze page title"""

        title_tag = soup.find('title')
        title = title_tag.text if title_tag else ""

        analysis = {
            "text": title,
            "length": len(title),
            "optimal_length": 50 <= len(title) <= 60,
            "contains_keyword": False,
            "score": 0
        }

        if keyword and keyword.lower() in title.lower():
            analysis["contains_keyword"] = True
            analysis["score"] += 50

        if analysis["optimal_length"]:
            analysis["score"] += 30
        elif len(title) > 0:
            analysis["score"] += 15

        if title_tag:
            analysis["score"] += 20

        return analysis

    async def _analyze_meta_description(
        self,
        soup: BeautifulSoup,
        keyword: Optional[str]
    ) -> Dict[str, Any]:
        """Analyze meta description"""

        meta_desc = soup.find('meta', {'name': 'description'})
        description = meta_desc.get('content', '') if meta_desc else ""

        analysis = {
            "text": description,
            "length": len(description),
            "optimal_length": 150 <= len(description) <= 160,
            "contains_keyword": False,
            "score": 0
        }

        if keyword and keyword.lower() in description.lower():
            analysis["contains_keyword"] = True
            analysis["score"] += 50

        if analysis["optimal_length"]:
            analysis["score"] += 30
        elif len(description) > 0:
            analysis["score"] += 15

        if meta_desc:
            analysis["score"] += 20

        return analysis

    async def _analyze_headings(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze heading structure"""

        headings = {
            "h1": [h.text for h in soup.find_all('h1')],
            "h2": [h.text for h in soup.find_all('h2')],
            "h3": [h.text for h in soup.find_all('h3')],
        }

        analysis = {
            "headings": headings,
            "h1_count": len(headings["h1"]),
            "h2_count": len(headings["h2"]),
            "structure_score": 0
        }

        # Check for single H1
        if analysis["h1_count"] == 1:
            analysis["structure_score"] += 40
        elif analysis["h1_count"] > 1:
            analysis["structure_score"] += 10

        # Check for H2s
        if analysis["h2_count"] >= 2:
            analysis["structure_score"] += 40

        # Check for hierarchy
        if headings["h1"] and headings["h2"]:
            analysis["structure_score"] += 20

        return analysis

    async def _analyze_content(
        self,
        soup: BeautifulSoup,
        keyword: Optional[str]
    ) -> Dict[str, Any]:
        """Analyze page content"""

        # Get main text content
        for script in soup(["script", "style"]):
            script.decompose()

        text = soup.get_text()
        words = text.split()

        analysis = {
            "word_count": len(words),
            "optimal_length": 1000 <= len(words) <= 3000,
            "keyword_density": 0.0,
            "keyword_count": 0,
            "score": 0
        }

        # Calculate keyword density
        if keyword:
            analysis["keyword_count"] = text.lower().count(keyword.lower())
            if len(words) > 0:
                analysis["keyword_density"] = (analysis["keyword_count"] / len(words)) * 100

            # Optimal density 1-3%
            if 1 <= analysis["keyword_density"] <= 3:
                analysis["score"] += 40
            elif analysis["keyword_count"] > 0:
                analysis["score"] += 20

        # Check length
        if analysis["optimal_length"]:
            analysis["score"] += 40
        elif len(words) >= 300:
            analysis["score"] += 20

        # Check paragraphs
        paragraphs = soup.find_all('p')
        if len(paragraphs) >= 3:
            analysis["score"] += 20

        return analysis

    async def _analyze_images(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze images"""

        images = soup.find_all('img')

        analysis = {
            "total_images": len(images),
            "images_with_alt": 0,
            "score": 0
        }

        for img in images:
            if img.get('alt'):
                analysis["images_with_alt"] += 1

        # Calculate score
        if analysis["total_images"] > 0:
            alt_percentage = (analysis["images_with_alt"] / analysis["total_images"]) * 100
            analysis["score"] = int(alt_percentage)

        return analysis

    async def _analyze_links(
        self,
        soup: BeautifulSoup,
        base_url: str
    ) -> Dict[str, Any]:
        """Analyze internal and external links"""

        links = soup.find_all('a', href=True)

        internal = []
        external = []
        base_domain = urlparse(base_url).netloc

        for link in links:
            href = link.get('href')
            full_url = urljoin(base_url, href)
            domain = urlparse(full_url).netloc

            if domain == base_domain:
                internal.append(full_url)
            else:
                external.append(full_url)

        analysis = {
            "total_links": len(links),
            "internal_links": len(internal),
            "external_links": len(external),
            "score": 0
        }

        # Score based on link presence
        if analysis["internal_links"] >= 3:
            analysis["score"] += 50

        if analysis["external_links"] >= 1:
            analysis["score"] += 30

        if analysis["total_links"] > 0:
            analysis["score"] += 20

        analysis["score"] = min(analysis["score"], 100)

        return analysis

    async def _analyze_technical(
        self,
        soup: BeautifulSoup,
        url: str
    ) -> Dict[str, Any]:
        """Analyze technical SEO factors"""

        analysis = {
            "https": url.startswith('https://'),
            "canonical": soup.find('link', {'rel': 'canonical'}) is not None,
            "robots_meta": soup.find('meta', {'name': 'robots'}) is not None,
            "schema_markup": soup.find('script', {'type': 'application/ld+json'}) is not None,
            "score": 0
        }

        if analysis["https"]:
            analysis["score"] += 30

        if analysis["canonical"]:
            analysis["score"] += 25

        if analysis["schema_markup"]:
            analysis["score"] += 25

        analysis["score"] += 20  # Base score

        return analysis

    async def _analyze_mobile(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze mobile optimization"""

        viewport = soup.find('meta', {'name': 'viewport'})

        analysis = {
            "viewport_meta": viewport is not None,
            "responsive_images": len(soup.find_all('img', {'srcset': True})) > 0,
            "score": 0
        }

        if analysis["viewport_meta"]:
            analysis["score"] += 50

        if analysis["responsive_images"]:
            analysis["score"] += 30

        analysis["score"] += 20  # Base score

        return analysis

    async def _calculate_seo_score(self, analysis: Dict[str, Any]) -> int:
        """Calculate overall SEO score"""

        scores = {
            "title": analysis.get("title", {}).get("score", 0) * 0.15,
            "meta_description": analysis.get("meta_description", {}).get("score", 0) * 0.10,
            "headings": analysis.get("headings", {}).get("structure_score", 0) * 0.15,
            "content": analysis.get("content", {}).get("score", 0) * 0.25,
            "images": analysis.get("images", {}).get("score", 0) * 0.10,
            "links": analysis.get("links", {}).get("score", 0) * 0.10,
            "technical": analysis.get("technical", {}).get("score", 0) * 0.10,
            "mobile": analysis.get("mobile", {}).get("score", 0) * 0.05
        }

        total_score = sum(scores.values())

        return int(total_score)

    async def _generate_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate SEO recommendations"""

        recommendations = []

        # Title recommendations
        if not analysis["title"].get("contains_keyword"):
            recommendations.append("Add your target keyword to the title tag")
        if not analysis["title"].get("optimal_length"):
            recommendations.append("Optimize title length to 50-60 characters")

        # Meta description
        if not analysis["meta_description"].get("contains_keyword"):
            recommendations.append("Include target keyword in meta description")

        # Content
        content = analysis.get("content", {})
        if content.get("word_count", 0) < 1000:
            recommendations.append(f"Increase content length (currently {content.get('word_count')} words, aim for 1000+)")

        # Headings
        if analysis["headings"].get("h1_count", 0) != 1:
            recommendations.append("Use exactly one H1 heading per page")

        # Images
        images = analysis.get("images", {})
        if images.get("total_images", 0) > images.get("images_with_alt", 0):
            recommendations.append("Add alt text to all images")

        # Links
        if analysis["links"].get("internal_links", 0) < 3:
            recommendations.append("Add more internal links (minimum 3-5)")

        # Technical
        if not analysis["technical"].get("https"):
            recommendations.append("Implement HTTPS for security and SEO")
        if not analysis["technical"].get("canonical"):
            recommendations.append("Add canonical tag to prevent duplicate content issues")
        if not analysis["technical"].get("schema_markup"):
            recommendations.append("Implement schema markup for rich snippets")

        return recommendations

    async def _generate_keyword_variations(self, seed: str) -> List[str]:
        """Generate keyword variations"""

        variations = [seed]

        # Add question variations
        questions = ["how to", "what is", "why is", "when to", "where to"]
        for q in questions:
            variations.append(f"{q} {seed}")

        # Add modifier variations
        modifiers = ["best", "top", "free", "online", "guide", "tips", "tutorial"]
        for mod in modifiers:
            variations.append(f"{seed} {mod}")
            variations.append(f"{mod} {seed}")

        # Add long-tail variations
        suffixes = ["for beginners", "2024", "comparison", "review", "vs"]
        for suffix in suffixes:
            variations.append(f"{seed} {suffix}")

        return variations[:50]

    async def _estimate_search_volume(self, keyword: str) -> int:
        """Estimate search volume (mock)"""
        # Mock implementation
        return len(keyword.split()) * 1000 + hash(keyword) % 10000

    async def _estimate_competition(self, keyword: str) -> float:
        """Estimate competition level (mock)"""
        return min((hash(keyword) % 100) / 100.0, 1.0)

    async def _estimate_cpc(self, keyword: str) -> float:
        """Estimate cost per click (mock)"""
        return round((hash(keyword) % 500) / 100.0, 2)

    async def _estimate_difficulty(self, keyword: str) -> int:
        """Estimate keyword difficulty (mock)"""
        return hash(keyword) % 100

    async def _fetch_serp_results(self, keyword: str, count: int) -> List[Dict[str, Any]]:
        """Fetch SERP results (mock)"""
        # Mock implementation
        return [
            {
                "url": f"https://example{i}.com/{keyword.replace(' ', '-')}",
                "title": f"Result {i}: {keyword.title()}",
                "position": i
            }
            for i in range(1, count + 1)
        ]

    async def _estimate_domain_authority(self, url: str) -> int:
        """Estimate domain authority (mock)"""
        return hash(urlparse(url).netloc) % 100

    async def _estimate_backlinks(self, url: str) -> int:
        """Estimate backlink count (mock)"""
        return hash(url) % 10000

    async def _identify_content_gaps(self, competitors: List[Dict[str, Any]]) -> List[str]:
        """Identify content gaps from competitor analysis"""
        gaps = [
            "Add more detailed examples and case studies",
            "Include data and statistics to support claims",
            "Create more comprehensive sections on subtopics",
            "Add visual content (infographics, charts)",
            "Include expert quotes or testimonials"
        ]
        return gaps[:3]

    async def _optimize_content(
        self,
        content: Dict[str, Any],
        primary_keyword: str,
        related_keywords: List[str]
    ) -> Dict[str, Any]:
        """Optimize generated content for SEO"""

        optimized = content.copy()

        # Add keyword-optimized title if not present
        if "title" not in optimized or not optimized["title"]:
            optimized["title"] = f"Complete Guide to {primary_keyword.title()}"

        # Add internal linking suggestions
        optimized["internal_links"] = [
            f"/{keyword.replace(' ', '-')}"
            for keyword in related_keywords[:3]
        ]

        # Add schema markup suggestion
        optimized["schema_markup"] = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": optimized.get("title"),
            "keywords": ", ".join([primary_keyword] + related_keywords)
        }

        return optimized


# Global instance
seo_service = SEOService()
