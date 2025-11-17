"""
Email Marketing Automation Service
Handles bulk email sending, tracking, and campaign management
"""
import asyncio
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from typing import List, Dict, Any, Optional
from pathlib import Path
import uuid
from datetime import datetime, timedelta
from loguru import logger
import aiosmtplib
from jinja2 import Template

from backend.core.config import settings
from backend.services.content_generator import content_generator


class EmailService:
    """
    Email marketing automation with tracking and throttling
    """

    def __init__(self):
        self.smtp_config = {
            "hostname": settings.SMTP_HOST,
            "port": settings.SMTP_PORT,
            "username": settings.SMTP_USER,
            "password": settings.SMTP_PASSWORD,
        }
        self.from_email = settings.SMTP_FROM_EMAIL or settings.SMTP_USER
        self.from_name = settings.SMTP_FROM_NAME

        # Rate limiting
        self.daily_sent = 0
        self.hourly_sent = 0
        self.last_reset = datetime.now()

    async def send_bulk_campaign(
        self,
        campaign_id: int,
        recipients: List[Dict[str, str]],
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
        template_vars: Optional[Dict[str, Any]] = None,
        track_opens: bool = True,
        track_clicks: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Send bulk email campaign with throttling

        Args:
            campaign_id: Campaign ID
            recipients: List of recipient dicts with email, name, custom_fields
            subject: Email subject
            html_content: HTML email content
            text_content: Plain text content
            template_vars: Variables for template rendering
            track_opens: Enable open tracking
            track_clicks: Enable click tracking

        Returns:
            Campaign results
        """
        logger.info(f"Starting bulk campaign {campaign_id} to {len(recipients)} recipients")

        results = {
            "total": len(recipients),
            "sent": 0,
            "failed": 0,
            "failed_emails": []
        }

        # Process in batches
        batch_size = settings.EMAIL_BATCH_SIZE
        delay = settings.EMAIL_DELAY_SECONDS

        for i in range(0, len(recipients), batch_size):
            batch = recipients[i:i + batch_size]

            # Check rate limits
            await self._check_rate_limits()

            # Send batch
            for recipient in batch:
                try:
                    # Personalize content
                    personalized_html = await self._personalize_content(
                        html_content,
                        recipient,
                        template_vars
                    )

                    # Add tracking pixels
                    if track_opens:
                        personalized_html = await self._add_open_tracking(
                            personalized_html,
                            campaign_id,
                            recipient["email"]
                        )

                    if track_clicks:
                        personalized_html = await self._add_click_tracking(
                            personalized_html,
                            campaign_id,
                            recipient["email"]
                        )

                    # Send email
                    success = await self._send_single_email(
                        to_email=recipient["email"],
                        to_name=recipient.get("name", ""),
                        subject=subject,
                        html_content=personalized_html,
                        text_content=text_content
                    )

                    if success:
                        results["sent"] += 1
                        self.daily_sent += 1
                        self.hourly_sent += 1
                    else:
                        results["failed"] += 1
                        results["failed_emails"].append(recipient["email"])

                    # Delay between emails
                    await asyncio.sleep(delay)

                except Exception as e:
                    logger.error(f"Failed to send to {recipient['email']}: {str(e)}")
                    results["failed"] += 1
                    results["failed_emails"].append(recipient["email"])

            logger.info(f"Batch {i // batch_size + 1} complete. Sent: {results['sent']}, Failed: {results['failed']}")

        logger.info(f"✅ Campaign {campaign_id} complete. Sent: {results['sent']}/{results['total']}")

        return results

    async def send_newsletter(
        self,
        subject: str,
        content: str,
        recipients: List[str],
        **kwargs
    ) -> Dict[str, Any]:
        """Send newsletter to subscriber list"""

        # Generate newsletter content
        newsletter_html = await self._generate_newsletter_html(content)

        recipients_list = [{"email": email, "name": ""} for email in recipients]

        return await self.send_bulk_campaign(
            campaign_id=uuid.uuid4().int,
            recipients=recipients_list,
            subject=subject,
            html_content=newsletter_html,
            track_opens=True,
            track_clicks=True
        )

    async def send_welcome_sequence(
        self,
        email: str,
        name: str,
        sequence_name: str = "default",
        **kwargs
    ) -> bool:
        """Send automated welcome email sequence"""

        sequences = {
            "default": [
                {
                    "delay": 0,
                    "subject": f"Welcome, {name}!",
                    "content": "Thank you for signing up! We're excited to have you."
                },
                {
                    "delay": 1,  # days
                    "subject": "Getting Started Guide",
                    "content": "Here's everything you need to get started..."
                },
                {
                    "delay": 3,
                    "subject": "Tips & Best Practices",
                    "content": "Here are some tips to help you succeed..."
                }
            ]
        }

        sequence = sequences.get(sequence_name, sequences["default"])

        for step in sequence:
            if step["delay"] > 0:
                await asyncio.sleep(step["delay"] * 86400)  # Convert days to seconds

            # Generate email content
            email_content = await content_generator.generate_email_content(
                email_type="welcome",
                subject=step["subject"],
                main_message=step["content"],
                recipient_name=name
            )

            # Send email
            await self._send_single_email(
                to_email=email,
                to_name=name,
                subject=step["subject"],
                html_content=await self._generate_email_html(email_content["body"]),
                text_content=email_content["body"]
            )

        return True

    async def send_abandoned_cart(
        self,
        email: str,
        name: str,
        cart_items: List[Dict[str, Any]],
        **kwargs
    ) -> bool:
        """Send abandoned cart recovery email"""

        # Generate cart recovery email
        email_content = await content_generator.generate_email_content(
            email_type="abandoned_cart",
            subject="You left something behind!",
            main_message=f"Complete your purchase of {len(cart_items)} items",
            recipient_name=name
        )

        # Add cart items to email
        html_content = await self._generate_cart_email_html(email_content["body"], cart_items)

        return await self._send_single_email(
            to_email=email,
            to_name=name,
            subject=email_content["subject"],
            html_content=html_content,
            text_content=email_content["body"]
        )

    async def _send_single_email(
        self,
        to_email: str,
        to_name: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None
    ) -> bool:
        """Send a single email via SMTP"""

        try:
            message = MIMEMultipart("alternative")
            message["From"] = f"{self.from_name} <{self.from_email}>"
            message["To"] = f"{to_name} <{to_email}>" if to_name else to_email
            message["Subject"] = subject

            # Add text part
            if text_content:
                text_part = MIMEText(text_content, "plain")
                message.attach(text_part)

            # Add HTML part
            html_part = MIMEText(html_content, "html")
            message.attach(html_part)

            # Send via aiosmtplib (async)
            async with aiosmtplib.SMTP(
                hostname=self.smtp_config["hostname"],
                port=self.smtp_config["port"],
                use_tls=True
            ) as smtp:
                if self.smtp_config["username"] and self.smtp_config["password"]:
                    await smtp.login(
                        self.smtp_config["username"],
                        self.smtp_config["password"]
                    )

                await smtp.send_message(message)

            logger.debug(f"✅ Email sent to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False

    async def _check_rate_limits(self):
        """Check and enforce rate limits"""

        now = datetime.now()

        # Reset hourly counter
        if (now - self.last_reset).seconds >= 3600:
            self.hourly_sent = 0
            self.last_reset = now

        # Reset daily counter
        if (now - self.last_reset).days >= 1:
            self.daily_sent = 0

        # Check limits
        if self.hourly_sent >= settings.EMAIL_HOURLY_LIMIT:
            wait_time = 3600 - (now - self.last_reset).seconds
            logger.warning(f"Hourly limit reached. Waiting {wait_time}s")
            await asyncio.sleep(wait_time)

        if self.daily_sent >= settings.EMAIL_DAILY_LIMIT:
            logger.error("Daily email limit reached")
            raise Exception("Daily email limit exceeded")

    async def _personalize_content(
        self,
        content: str,
        recipient: Dict[str, Any],
        template_vars: Optional[Dict[str, Any]] = None
    ) -> str:
        """Personalize email content with recipient data"""

        variables = {
            "name": recipient.get("name", ""),
            "email": recipient.get("email", ""),
            **(recipient.get("custom_fields", {})),
            **(template_vars or {})
        }

        try:
            template = Template(content)
            return template.render(**variables)
        except Exception as e:
            logger.error(f"Template rendering failed: {str(e)}")
            return content

    async def _add_open_tracking(self, html: str, campaign_id: int, email: str) -> str:
        """Add tracking pixel for open tracking"""

        tracking_pixel = f'<img src="https://track.example.com/open/{campaign_id}/{email}" width="1" height="1" alt="" />'

        # Add before closing body tag
        if "</body>" in html:
            return html.replace("</body>", f"{tracking_pixel}</body>")
        else:
            return html + tracking_pixel

    async def _add_click_tracking(self, html: str, campaign_id: int, email: str) -> str:
        """Add click tracking to links"""
        # Simple implementation - can be enhanced
        import re

        def replace_link(match):
            url = match.group(1)
            tracked_url = f"https://track.example.com/click/{campaign_id}/{email}?url={url}"
            return f'href="{tracked_url}"'

        return re.sub(r'href="([^"]+)"', replace_link, html)

    async def _generate_email_html(self, content: str) -> str:
        """Generate HTML email from plain text"""

        template = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .content {{ background: #ffffff; padding: 20px; }}
        .footer {{ text-align: center; padding: 20px; color: #999; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="content">
            {content.replace('\n', '<br>')}
        </div>
        <div class="footer">
            <p>You're receiving this email because you signed up at our website.</p>
            <p><a href="{{{{ unsubscribe_url }}}}">Unsubscribe</a></p>
        </div>
    </div>
</body>
</html>
"""
        return template

    async def _generate_newsletter_html(self, content: str) -> str:
        """Generate newsletter HTML template"""

        return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: 'Helvetica', Arial, sans-serif; margin: 0; padding: 0; background-color: #f4f4f4; }}
        .newsletter {{ max-width: 600px; margin: 20px auto; background: #ffffff; }}
        .header {{ background: #4CAF50; color: white; padding: 20px; text-align: center; }}
        .content {{ padding: 30px; }}
        .footer {{ background: #333; color: white; padding: 20px; text-align: center; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="newsletter">
        <div class="header">
            <h1>Newsletter</h1>
        </div>
        <div class="content">
            {content}
        </div>
        <div class="footer">
            <p>&copy; 2024 Your Company. All rights reserved.</p>
            <p><a href="{{{{ unsubscribe_url }}}}" style="color: #4CAF50;">Unsubscribe</a></p>
        </div>
    </div>
</body>
</html>
"""

    async def _generate_cart_email_html(
        self,
        content: str,
        cart_items: List[Dict[str, Any]]
    ) -> str:
        """Generate abandoned cart email HTML"""

        items_html = ""
        for item in cart_items:
            items_html += f"""
            <div style="border-bottom: 1px solid #eee; padding: 10px 0;">
                <strong>{item.get('name', 'Product')}</strong><br>
                Price: ${item.get('price', 0):.2f}
            </div>
            """

        return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
</head>
<body style="font-family: Arial, sans-serif;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h2>You left items in your cart!</h2>
        <p>{content}</p>

        <h3>Your Cart:</h3>
        {items_html}

        <div style="margin-top: 30px; text-align: center;">
            <a href="{{{{ checkout_url }}}}" style="background: #4CAF50; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                Complete Your Purchase
            </a>
        </div>
    </div>
</body>
</html>
"""


# Global instance
email_service = EmailService()
