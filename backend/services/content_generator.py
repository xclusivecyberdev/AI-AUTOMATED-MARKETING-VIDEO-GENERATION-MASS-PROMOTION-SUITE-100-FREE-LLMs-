"""
AI Content Creation Engine
Generates marketing copy, blogs, ads, social posts, etc.
"""
from typing import Dict, Any, List, Optional
from loguru import logger
import json

from backend.services.llm_manager import llm_manager
from backend.core.config import settings


class ContentGenerator:
    """
    AI-powered content generation for marketing
    """

    def __init__(self):
        self.llm = llm_manager

    async def generate_marketing_copy(
        self,
        product_info: str,
        content_type: str,
        target_audience: Optional[str] = None,
        tone: str = "professional",
        length: str = "medium",
        additional_context: Optional[str] = None,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate marketing copy for various purposes

        Args:
            product_info: Product/service information
            content_type: Type of content (blog_post, ad_copy, social_post, etc.)
            target_audience: Target audience description
            tone: Writing tone
            length: Content length (short, medium, long)
            additional_context: Additional context or requirements
            model_name: LLM model to use

        Returns:
            Generated content with metadata
        """
        # Build the prompt based on content type
        system_prompt = self._build_system_prompt(content_type, tone)
        user_prompt = self._build_user_prompt(
            product_info,
            content_type,
            target_audience,
            length,
            additional_context
        )

        # Format prompt for the model
        formatted_prompt = self.llm.format_prompt(system_prompt, user_prompt, model_name)

        # Generate content
        logger.info(f"Generating {content_type} for: {product_info[:50]}...")
        generated_text = await self.llm.generate(
            formatted_prompt,
            model_name=model_name,
            max_tokens=self._get_max_tokens(length),
            temperature=0.7
        )

        # Extract keywords and hashtags
        keywords = await self._extract_keywords(generated_text)
        hashtags = await self._generate_hashtags(product_info, generated_text)

        return {
            "content": generated_text,
            "content_type": content_type,
            "keywords": keywords,
            "hashtags": hashtags,
            "model_used": model_name or settings.LLM_DEFAULT_MODEL,
            "metadata": {
                "product_info": product_info,
                "target_audience": target_audience,
                "tone": tone,
                "length": length
            }
        }

    async def generate_blog_post(
        self,
        topic: str,
        keywords: List[str],
        word_count: int = 1500,
        tone: str = "informative",
        include_intro: bool = True,
        include_conclusion: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """Generate SEO-optimized blog post"""

        system_prompt = f"""You are an expert content writer specializing in SEO-optimized blog posts.
Write in a {tone} tone. Focus on providing value and engaging the reader."""

        user_prompt = f"""Write a comprehensive blog post about: {topic}

Target word count: {word_count} words
Keywords to include naturally: {', '.join(keywords)}

Structure:
{"- Compelling introduction" if include_intro else ""}
- Clear headings and subheadings (use H2, H3)
- Detailed body content with examples
- Bullet points where appropriate
{"- Strong conclusion with call-to-action" if include_conclusion else ""}

Make it engaging, informative, and SEO-friendly."""

        formatted_prompt = self.llm.format_prompt(system_prompt, user_prompt)

        generated_text = await self.llm.generate(
            formatted_prompt,
            max_tokens=word_count * 2,  # Account for tokens vs words
            temperature=0.8
        )

        return {
            "title": await self._extract_title(generated_text),
            "content": generated_text,
            "keywords": keywords,
            "word_count": len(generated_text.split()),
            "seo_score": await self._calculate_seo_score(generated_text, keywords)
        }

    async def generate_ad_copy(
        self,
        product_info: str,
        platform: str,
        objective: str = "conversions",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate ad copy for different platforms

        Platforms: google_ads, facebook_ads, instagram_ads, tiktok_ads
        """

        platform_specs = {
            "google_ads": {
                "headline_max": 30,
                "description_max": 90,
                "headlines_count": 3
            },
            "facebook_ads": {
                "headline_max": 40,
                "primary_text_max": 125,
                "description_max": 30
            },
            "instagram_ads": {
                "caption_max": 2200,
                "hashtags_max": 30
            },
            "tiktok_ads": {
                "text_max": 100,
                "hashtags_count": 5
            }
        }

        specs = platform_specs.get(platform, platform_specs["google_ads"])

        system_prompt = f"""You are an expert ad copywriter specializing in {platform} advertising.
Create compelling, conversion-focused ad copy that follows platform best practices."""

        user_prompt = f"""Create ad copy for {platform}:

Product/Service: {product_info}
Objective: {objective}

Platform specifications: {json.dumps(specs, indent=2)}

Generate multiple variations focusing on different value propositions and emotional triggers."""

        formatted_prompt = self.llm.format_prompt(system_prompt, user_prompt)

        generated_text = await self.llm.generate(
            formatted_prompt,
            max_tokens=500,
            temperature=0.9  # Higher creativity for ads
        )

        return {
            "platform": platform,
            "ad_copy": generated_text,
            "variations": await self._parse_ad_variations(generated_text),
            "platform_specs": specs
        }

    async def generate_social_post(
        self,
        content: str,
        platform: str,
        include_hashtags: bool = True,
        include_cta: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """Generate optimized social media post"""

        platform_guidelines = {
            "facebook": "Conversational, storytelling, use questions",
            "instagram": "Visual-focused, emoji-friendly, aspirational",
            "twitter": "Concise, witty, trending topics",
            "linkedin": "Professional, thought leadership, industry insights",
            "tiktok": "Trendy, authentic, entertainment-focused"
        }

        guideline = platform_guidelines.get(platform.lower(), "engaging and authentic")

        system_prompt = f"""You are a social media expert for {platform}.
Create {guideline} content that drives engagement."""

        user_prompt = f"""Create a {platform} post about:
{content}

{"Include relevant hashtags." if include_hashtags else ""}
{"Include a compelling call-to-action." if include_cta else ""}

Make it platform-appropriate and engagement-optimized."""

        formatted_prompt = self.llm.format_prompt(system_prompt, user_prompt)

        generated_text = await self.llm.generate(
            formatted_prompt,
            max_tokens=300,
            temperature=0.8
        )

        hashtags = await self._generate_hashtags(content, generated_text) if include_hashtags else []

        return {
            "platform": platform,
            "post": generated_text,
            "hashtags": hashtags,
            "estimated_best_time": await self._suggest_posting_time(platform)
        }

    async def generate_product_description(
        self,
        product_name: str,
        features: List[str],
        benefits: List[str],
        target_audience: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Generate compelling product description"""

        system_prompt = """You are an expert e-commerce copywriter.
Create compelling product descriptions that convert browsers into buyers."""

        user_prompt = f"""Create a product description for:

Product: {product_name}
Features: {', '.join(features)}
Benefits: {', '.join(benefits)}
Target Audience: {target_audience}

Structure:
1. Attention-grabbing opening
2. Key features and benefits
3. Social proof elements
4. Strong call-to-action

Focus on benefits over features and use persuasive language."""

        formatted_prompt = self.llm.format_prompt(system_prompt, user_prompt)

        generated_text = await self.llm.generate(
            formatted_prompt,
            max_tokens=500,
            temperature=0.7
        )

        return {
            "description": generated_text,
            "features": features,
            "benefits": benefits,
            "target_audience": target_audience
        }

    async def generate_email_content(
        self,
        email_type: str,
        subject: str,
        main_message: str,
        recipient_name: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate email content

        Types: newsletter, promotional, welcome, abandoned_cart, re_engagement
        """

        system_prompt = f"""You are an email marketing expert.
Create {email_type} emails that drive opens, clicks, and conversions."""

        user_prompt = f"""Create a {email_type} email:

Subject line: {subject}
Main message: {main_message}
{"Recipient: " + recipient_name if recipient_name else ""}

Include:
- Compelling preheader text
- Engaging body copy
- Clear call-to-action
- Personalization where appropriate

Format in HTML-friendly plain text."""

        formatted_prompt = self.llm.format_prompt(system_prompt, user_prompt)

        generated_text = await self.llm.generate(
            formatted_prompt,
            max_tokens=800,
            temperature=0.7
        )

        return {
            "subject": subject,
            "body": generated_text,
            "email_type": email_type,
            "preheader": await self._extract_preheader(generated_text)
        }

    async def generate_youtube_script(
        self,
        topic: str,
        duration_minutes: int,
        style: str = "educational",
        **kwargs
    ) -> Dict[str, Any]:
        """Generate YouTube video script with narration"""

        system_prompt = f"""You are a YouTube content creator specializing in {style} videos.
Create engaging scripts with clear structure and strong hooks."""

        user_prompt = f"""Create a {duration_minutes}-minute YouTube script about: {topic}

Style: {style}

Structure:
1. HOOK (0:00-0:15) - Grab attention immediately
2. INTRO (0:15-0:30) - Set context
3. MAIN CONTENT - Deliver value with clear sections
4. CALL-TO-ACTION - Subscribe, like, comment
5. OUTRO - Closing thoughts

Include timestamps and scene descriptions.
Write in a conversational, engaging tone suitable for voiceover."""

        formatted_prompt = self.llm.format_prompt(system_prompt, user_prompt)

        generated_text = await self.llm.generate(
            formatted_prompt,
            max_tokens=duration_minutes * 150,  # ~150 words per minute
            temperature=0.8
        )

        return {
            "script": generated_text,
            "duration_minutes": duration_minutes,
            "style": style,
            "narration_text": await self._extract_narration(generated_text)
        }

    # Helper methods

    def _build_system_prompt(self, content_type: str, tone: str) -> str:
        """Build system prompt based on content type"""
        base = "You are an expert marketing content creator."

        type_specific = {
            "blog_post": "Specialize in SEO-optimized, engaging blog content.",
            "ad_copy": "Specialize in conversion-focused advertising copy.",
            "social_post": "Specialize in viral, engaging social media content.",
            "email": "Specialize in high-converting email marketing.",
            "product_description": "Specialize in persuasive e-commerce copywriting.",
            "landing_page": "Specialize in high-converting landing page copy."
        }

        specific = type_specific.get(content_type, "Create compelling marketing content.")

        return f"{base} {specific} Write in a {tone} tone."

    def _build_user_prompt(
        self,
        product_info: str,
        content_type: str,
        target_audience: Optional[str],
        length: str,
        additional_context: Optional[str]
    ) -> str:
        """Build user prompt"""
        prompt = f"Create {content_type} for:\n{product_info}\n\n"

        if target_audience:
            prompt += f"Target Audience: {target_audience}\n"

        length_guidance = {
            "short": "Keep it concise and punchy (100-200 words).",
            "medium": "Provide moderate detail (300-500 words).",
            "long": "Create comprehensive content (800-1500 words)."
        }
        prompt += length_guidance.get(length, length_guidance["medium"]) + "\n"

        if additional_context:
            prompt += f"\nAdditional context: {additional_context}\n"

        return prompt

    def _get_max_tokens(self, length: str) -> int:
        """Get max tokens based on length"""
        return {
            "short": 300,
            "medium": 800,
            "long": 2500
        }.get(length, 800)

    async def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from generated content"""
        # Simple keyword extraction (can be enhanced with NLP)
        words = text.lower().split()
        # Filter common words and return unique keywords
        stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for"}
        keywords = [w for w in set(words) if len(w) > 4 and w not in stop_words]
        return keywords[:10]

    async def _generate_hashtags(self, product_info: str, content: str) -> List[str]:
        """Generate relevant hashtags"""
        # Extract key terms and convert to hashtags
        keywords = await self._extract_keywords(product_info + " " + content)
        hashtags = [f"#{word.capitalize()}" for word in keywords[:5]]
        return hashtags

    async def _extract_title(self, content: str) -> str:
        """Extract title from content"""
        lines = content.split('\n')
        return lines[0].replace('#', '').strip() if lines else "Untitled"

    async def _calculate_seo_score(self, content: str, keywords: List[str]) -> int:
        """Calculate basic SEO score"""
        score = 50  # Base score

        # Check keyword presence
        content_lower = content.lower()
        for keyword in keywords:
            if keyword.lower() in content_lower:
                score += 10

        # Check length
        word_count = len(content.split())
        if 1000 <= word_count <= 3000:
            score += 20

        return min(score, 100)

    async def _parse_ad_variations(self, text: str) -> List[Dict[str, str]]:
        """Parse ad copy into variations"""
        # Simple parsing - can be enhanced
        variations = []
        lines = [l.strip() for l in text.split('\n') if l.strip()]

        variation = {}
        for line in lines:
            if line.startswith('Headline'):
                variation['headline'] = line.split(':', 1)[1].strip() if ':' in line else line
            elif line.startswith('Description'):
                variation['description'] = line.split(':', 1)[1].strip() if ':' in line else line
                variations.append(variation)
                variation = {}

        return variations if variations else [{"copy": text}]

    async def _suggest_posting_time(self, platform: str) -> str:
        """Suggest best posting time for platform"""
        best_times = {
            "facebook": "1-3 PM weekdays",
            "instagram": "11 AM - 1 PM weekdays",
            "twitter": "12-3 PM weekdays",
            "linkedin": "7-8 AM, 5-6 PM weekdays",
            "tiktok": "6-9 PM weekdays"
        }
        return best_times.get(platform.lower(), "12 PM weekdays")

    async def _extract_preheader(self, email_content: str) -> str:
        """Extract preheader text from email"""
        lines = email_content.split('\n')
        return lines[0][:100] if lines else ""

    async def _extract_narration(self, script: str) -> str:
        """Extract narration text from script (remove stage directions)"""
        # Remove lines with brackets (stage directions)
        lines = script.split('\n')
        narration = [l for l in lines if not ('[' in l and ']' in l)]
        return '\n'.join(narration)


# Global instance
content_generator = ContentGenerator()
