# SEO & Backlink Automation Guide

Complete guide for using the SEO and backlink automation features.

## Table of Contents

1. [SEO Analysis](#seo-analysis)
2. [Keyword Research](#keyword-research)
3. [Content Optimization](#content-optimization)
4. [Backlink Building](#backlink-building)
5. [Ranking Tracking](#ranking-tracking)
6. [Best Practices](#best-practices)

## SEO Analysis

### Analyze Any URL

```bash
curl -X POST http://localhost:8000/api/seo/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/blog-post",
    "target_keyword": "eco-friendly products"
  }'
```

**Response includes:**
- Title tag analysis
- Meta description review
- Heading structure
- Content quality
- Image optimization
- Link profile
- Technical SEO factors
- Mobile optimization
- Overall SEO score (0-100)
- Actionable recommendations

### Understanding SEO Scores

| Score | Rating | Meaning |
|-------|--------|---------|
| 90-100 | Excellent | Highly optimized |
| 75-89 | Good | Well optimized, minor improvements |
| 60-74 | Fair | Needs optimization |
| Below 60 | Poor | Major issues to fix |

## Keyword Research

### Find Keyword Opportunities

```python
from backend.services.seo_service import seo_service

# Research keywords
keywords = await seo_service.keyword_research(
    seed_keyword="sustainable living",
    count=50
)

# Results include:
# - Search volume
# - Competition level
# - CPC estimates
# - Difficulty score
# - Related keywords
```

### Keyword Selection Strategy

1. **High Volume + Low Competition** = Best opportunities
2. **Long-tail keywords** (3+ words) = Easier to rank
3. **Commercial intent** = Better conversions
4. **Local keywords** = If targeting specific location

### Example Keyword Research

```bash
curl -X POST http://localhost:8000/api/seo/keywords/research \
  -H "Content-Type: application/json" \
  -d '{
    "seed_keyword": "water bottle",
    "count": 20
  }'
```

## Content Optimization

### Generate SEO Content

```bash
curl -X POST http://localhost:8000/api/seo/content/generate \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "best eco-friendly water bottles",
    "content_type": "blog_post",
    "word_count": 1500
  }'
```

### On-Page SEO Checklist

- [ ] Primary keyword in title tag
- [ ] Keyword in first 100 words
- [ ] Keyword in H1 heading
- [ ] Related keywords in H2/H3 headings
- [ ] Keyword density 1-3%
- [ ] 1000+ words of quality content
- [ ] 3+ internal links
- [ ] 1+ external links to authority sites
- [ ] Alt text on all images
- [ ] Meta description (150-160 chars)
- [ ] URL slug contains keyword
- [ ] Mobile-friendly design
- [ ] Fast page load speed (<3s)

### Content Optimization Tips

1. **Write for humans first**, search engines second
2. **Use natural language**, avoid keyword stuffing
3. **Add value** - answer user questions
4. **Include multimedia** - images, videos
5. **Update regularly** - fresh content ranks better
6. **Add schema markup** for rich snippets

## Backlink Building

### Automated Backlink Campaign

```bash
curl -X POST http://localhost:8000/api/seo/backlinks/campaign \
  -H "Content-Type: application/json" \
  -d '{
    "target_url": "https://example.com/product",
    "anchor_texts": [
      "eco-friendly water bottle",
      "sustainable water bottle",
      "click here",
      "example.com"
    ],
    "strategies": [
      "web2",
      "directory",
      "blog_comment"
    ],
    "daily_limit": 10,
    "tier_level": 1
  }'
```

### Backlink Strategies

#### 1. Web 2.0 Backlinks
**Platforms**: Blogger, WordPress.com, Medium, Tumblr

**Quality**: Medium to High
**Dofollow**: Yes
**Time**: Slow (manual moderation)

```python
await backlink_service.create_web2_backlinks(
    target_url="https://example.com",
    anchor_text="eco-friendly products",
    count=5
)
```

#### 2. Directory Submissions
**Platforms**: Business directories, niche directories

**Quality**: Medium
**Dofollow**: Varies
**Time**: Medium (approval needed)

#### 3. Blog Comments
**Platforms**: Industry blogs, authority sites

**Quality**: Low to Medium
**Dofollow**: Sometimes
**Time**: Fast

**Best Practices**:
- Add genuine value
- Avoid generic comments
- Target relevant blogs
- Don't overdo it (looks spammy)

#### 4. Wiki Backlinks
**Platforms**: Wikia, Fandom, niche wikis

**Quality**: Medium to High
**Dofollow**: Sometimes
**Time**: Medium

#### 5. Press Releases
**Platforms**: Free PR distribution sites

**Quality**: Medium
**Dofollow**: Yes
**Time**: Fast to Medium

### Tiered Link Building

**Tier 1**: Direct links to your site
- High-quality content
- Relevant websites
- Natural anchor text distribution

**Tier 2**: Links to Tier 1 properties
- Build authority for Tier 1 links
- More aggressive tactics acceptable
- Higher volume

**Tier 3**: Links to Tier 2 properties
- Mass backlinks
- Social bookmarks
- Forum profiles

### Anchor Text Distribution

**Recommended mix**:
- 30% - Exact match ("eco-friendly water bottle")
- 25% - Partial match ("best water bottles")
- 20% - Branded ("YourBrand")
- 15% - Generic ("click here", "read more")
- 10% - URLs ("https://example.com")

### White Hat vs Gray Hat

**White Hat** (Safe, Slow)
- Guest posting
- Quality content
- Outreach
- Digital PR
- Broken link building

**Gray Hat** (Faster, Some Risk)
- Web 2.0 networks
- Blog comments
- Directory submissions
- Tiered link building

**Black Hat** (Avoid!)
- Link farms
- PBN networks
- Paid links
- Link exchanges
- Automated spam

## Ranking Tracking

### Track Keyword Rankings

```bash
curl -X POST http://localhost:8000/api/seo/ranking/check \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com",
    "keyword": "eco-friendly water bottle"
  }'
```

### Automated Daily Tracking

Rankings are automatically updated daily at 2 AM via Celery scheduler.

Monitor progress:
- Position changes
- Page changes (1st page, 2nd page, etc.)
- Ranking history
- Competitor movements

## Competitor Analysis

```bash
curl -X POST http://localhost:8000/api/seo/competitors/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "eco-friendly water bottle",
    "count": 10
  }'
```

**Insights gained**:
- Competitor content length
- Their backlink profile
- Domain authority
- Content gaps
- Ranking factors

## Best Practices

### SEO Best Practices

1. **Quality Over Quantity**
   - Better to have 10 quality backlinks than 100 spam links

2. **Natural Link Velocity**
   - Don't build 100 links overnight
   - Gradual growth looks natural
   - Use daily limits

3. **Diversify Link Sources**
   - Multiple platforms
   - Different domain authorities
   - Various anchor texts

4. **Monitor Backlink Health**
   - Regular verification
   - Remove toxic links
   - Check indexation

5. **Content First**
   - Create linkable assets
   - Quality content attracts natural links
   - Answer user intent

### Automation Guidelines

**Safe Daily Limits**:
- Web 2.0: 2-3 per day
- Directories: 5-10 per day
- Blog comments: 5-10 per day
- Total: 10-20 per day max

**Delays Between Actions**:
- Minimum: 60 seconds
- Recommended: 2-5 minutes
- Random delays look more natural

### Avoiding Penalties

**DON'T**:
- Build too fast
- Use exact match anchors exclusively
- Target irrelevant sites
- Buy links
- Use automated spam
- Ignore quality

**DO**:
- Build gradually
- Vary anchor texts
- Target relevant niches
- Create quality content
- Monitor your backlink profile
- Focus on user experience

## Tools Integration

### Google Search Console
Monitor:
- Indexation status
- Search queries
- Click-through rates
- Manual actions

### Google Analytics
Track:
- Organic traffic
- Bounce rates
- Conversions
- User behavior

## Monitoring & Reporting

### Weekly Tasks
- [ ] Check ranking positions
- [ ] Verify new backlinks
- [ ] Monitor traffic changes
- [ ] Review GSC data

### Monthly Tasks
- [ ] Full SEO audit
- [ ] Backlink profile review
- [ ] Content performance analysis
- [ ] Competitor analysis
- [ ] Strategy adjustment

## Advanced Strategies

### Content Clusters
Create topic clusters:
- Pillar page (comprehensive guide)
- Cluster content (specific topics)
- Internal linking between all

### Featured Snippets
Optimize for position zero:
- Answer questions directly
- Use lists and tables
- Structured data markup
- Clear headings

### Local SEO
For local businesses:
- Google Business Profile
- Local citations
- Location pages
- Local backlinks

## Troubleshooting

### Not Ranking?
1. Check indexation (site:example.com)
2. Verify keyword targeting
3. Analyze competition
4. Build more backlinks
5. Improve content quality

### Dropped Rankings?
1. Check for penalties
2. Review backlink profile
3. Check for duplicate content
4. Verify technical SEO
5. Analyze competitor changes

### Backlinks Not Indexing?
1. Wait (can take weeks)
2. Build links to backlinks (Tier 2)
3. Share on social media
4. Submit to Google
5. Check if site is indexed

## Resources

- [Google SEO Starter Guide](https://developers.google.com/search/docs/beginner/seo-starter-guide)
- [Moz Beginner's Guide to SEO](https://moz.com/beginners-guide-to-seo)
- [Ahrefs SEO Guide](https://ahrefs.com/seo)
- [Search Engine Journal](https://www.searchenginejournal.com/)
