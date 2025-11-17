# API Documentation

Complete API reference for the AI Marketing Suite.

## Base URL

```
http://localhost:8000
```

## Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Authentication

Most endpoints require authentication. Use JWT tokens:

```bash
# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "pass"}'

# Use token
curl -X GET http://localhost:8000/api/campaigns \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Content Generation

### Generate Marketing Copy

```bash
POST /api/content/generate
```

**Request:**
```json
{
  "product_info": "Eco-friendly water bottle",
  "content_type": "social_post",
  "target_audience": "millennials",
  "tone": "casual",
  "length": "medium"
}
```

**Response:**
```json
{
  "content": "Generated marketing copy...",
  "content_type": "social_post",
  "keywords": ["eco-friendly", "sustainable"],
  "hashtags": ["#EcoFriendly", "#Sustainable"],
  "model_used": "mixtral-8x7b"
}
```

### Generate Blog Post

```bash
POST /api/content/blog-post
```

**Request:**
```json
{
  "topic": "Benefits of eco-friendly products",
  "keywords": ["eco-friendly", "sustainable", "green"],
  "word_count": 1500,
  "tone": "informative"
}
```

### Generate Ad Copy

```bash
POST /api/content/ad-copy
```

Supported platforms: `google_ads`, `facebook_ads`, `instagram_ads`, `tiktok_ads`

### Generate Social Post

```bash
POST /api/content/social-post
```

## Video Generation

### Create Marketing Video

```bash
POST /api/video/create
```

**Request:**
```json
{
  "script": "Welcome to our product...",
  "scenes": [
    {
      "description": "Product showcase",
      "duration": 5,
      "text": "Our Product"
    }
  ],
  "duration": 30,
  "resolution": "1920x1080",
  "style": "modern",
  "add_subtitles": true,
  "add_voiceover": true
}
```

### Create TikTok/Reel

```bash
POST /api/video/tiktok-reel
```

### Create Product Ad

```bash
POST /api/video/product-ad
```

## Email Marketing

### Send Bulk Campaign

```bash
POST /api/email/campaign/bulk
```

**Request:**
```json
{
  "campaign_id": 123,
  "recipients": [
    {
      "email": "user@example.com",
      "name": "John Doe"
    }
  ],
  "subject": "Special Offer!",
  "html_content": "<html>...</html>",
  "track_opens": true,
  "track_clicks": true
}
```

### Send Newsletter

```bash
POST /api/email/newsletter
```

### Campaign Statistics

```bash
GET /api/email/stats/{campaign_id}
```

## Social Media

### Post to Platform

```bash
POST /api/social/post
```

**Request:**
```json
{
  "platform": "instagram",
  "content": "Check out our new product!",
  "media_urls": ["https://example.com/image.jpg"],
  "hashtags": ["#Product", "#Launch"],
  "scheduled_time": "2024-01-01T12:00:00Z"
}
```

### Multi-Platform Campaign

```bash
POST /api/social/multi-platform
```

**Request:**
```json
{
  "product_info": "Eco-friendly water bottle",
  "platforms": ["facebook", "instagram", "twitter"],
  "auto_optimize": true
}
```

### Track Engagement

```bash
GET /api/social/engagement/{platform}/{post_id}
```

### Supported Platforms

```bash
GET /api/social/platforms
```

## SEO & Backlinks

### SEO Analysis

```bash
POST /api/seo/analyze
```

**Request:**
```json
{
  "url": "https://example.com/blog-post",
  "target_keyword": "eco-friendly products"
}
```

**Response:**
```json
{
  "url": "https://example.com/blog-post",
  "overall_score": 78,
  "title": {
    "text": "...",
    "score": 85,
    "contains_keyword": true
  },
  "recommendations": [
    "Add more internal links",
    "Optimize images with alt text"
  ]
}
```

### Keyword Research

```bash
POST /api/seo/keywords/research
```

**Request:**
```json
{
  "seed_keyword": "water bottle",
  "count": 50
}
```

### Competitor Analysis

```bash
POST /api/seo/competitors/analyze
```

### Check Ranking

```bash
POST /api/seo/ranking/check
```

### Backlink Campaign

```bash
POST /api/seo/backlinks/campaign
```

**Request:**
```json
{
  "target_url": "https://example.com",
  "anchor_texts": [
    "eco-friendly products",
    "sustainable living",
    "example.com"
  ],
  "strategies": ["web2", "directory", "blog_comment"],
  "daily_limit": 10,
  "tier_level": 1
}
```

**Response:**
```json
{
  "target_url": "https://example.com",
  "total_created": 8,
  "total_failed": 2,
  "backlinks": [
    {
      "type": "web2",
      "source_url": "https://blogger.com/post/123",
      "status": "created"
    }
  ]
}
```

## Campaigns

### Create Campaign

```bash
POST /api/campaigns/create
```

**Request:**
```json
{
  "name": "Product Launch Q1",
  "description": "Marketing campaign for new product",
  "product_info": {
    "name": "Eco Bottle",
    "price": "$29.99"
  },
  "niche": "sustainable living",
  "target_audience": {
    "age": "25-45",
    "interests": ["sustainability", "health"]
  },
  "tone": "casual",
  "goals": ["awareness", "conversions"]
}
```

### Get Campaign

```bash
GET /api/campaigns/{campaign_id}
```

### List Campaigns

```bash
GET /api/campaigns?skip=0&limit=10
```

## Analytics

### Overview

```bash
GET /api/analytics/overview?days=30
```

**Response:**
```json
{
  "period_days": 30,
  "content_generated": 150,
  "videos_created": 25,
  "emails_sent": 5000,
  "social_posts": 200,
  "backlinks_created": 150,
  "engagement_rate": 4.5
}
```

### Content Analytics

```bash
GET /api/analytics/content?days=30
```

### Social Analytics

```bash
GET /api/analytics/social?platform=instagram
```

### Email Analytics

```bash
GET /api/analytics/email
```

### SEO Analytics

```bash
GET /api/analytics/seo
```

## Error Responses

All errors return JSON with this format:

```json
{
  "error": "Error type",
  "detail": "Detailed error message"
}
```

### HTTP Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error

## Rate Limiting

- **Default**: 60 requests per minute
- **Bulk operations**: Lower limits apply

Rate limit headers:
```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1640000000
```

## Pagination

List endpoints support pagination:

```bash
GET /api/campaigns?skip=0&limit=10
```

Response includes:
```json
{
  "data": [...],
  "total": 100,
  "skip": 0,
  "limit": 10
}
```

## Webhooks

Configure webhooks for events:

- `content.generated`
- `video.completed`
- `email.sent`
- `social.posted`
- `backlink.created`

## Code Examples

### Python

```python
import requests

API_URL = "http://localhost:8000"

# Generate content
response = requests.post(
    f"{API_URL}/api/content/generate",
    json={
        "product_info": "Eco-friendly water bottle",
        "content_type": "blog_post"
    }
)

content = response.json()
print(content["content"])
```

### JavaScript

```javascript
const API_URL = "http://localhost:8000";

// Generate content
const response = await fetch(`${API_URL}/api/content/generate`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    product_info: "Eco-friendly water bottle",
    content_type: "blog_post"
  })
});

const content = await response.json();
console.log(content.content);
```

### cURL

```bash
# Generate blog post
curl -X POST http://localhost:8000/api/content/blog-post \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Eco-friendly living",
    "keywords": ["sustainable", "green", "eco-friendly"],
    "word_count": 1500
  }'
```

## SDKs

Official SDKs coming soon for:
- Python
- JavaScript/TypeScript
- PHP
- Ruby

## Support

- **Issues**: GitHub Issues
- **Documentation**: /docs
- **API Status**: http://localhost:8000/health
