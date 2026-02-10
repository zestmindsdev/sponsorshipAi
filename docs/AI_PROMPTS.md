# AI Prompts & Sample Outputs

This document shows the actual prompts used by the AI service and example outputs for the validation sprint.

---

## 1. Talent Intelligence Analysis

### Input:
```python
{
  "talent_name": "Marcus Johnson",
  "talent_category": "athlete",
  "market": "US",
  "excluded_categories": ["alcohol", "gambling"]
}
```

### System Prompt:
```
You are an expert sponsorship strategist analyzing talent for brand partnerships.
Return ONLY valid JSON with this exact structure:
{
  "audience_summary": {
    "demographics": {"age_range": "string", "gender_split": "string", "location": "string"},
    "psychographics": {"interests": ["string"], "values": ["string"]},
    "size_estimate": "string"
  },
  "brand_affinity_themes": {
    "themes": ["theme1", "theme2"],
    "rationale": "why these themes matter"
  },
  "sponsor_categories": [
    {
      "category": "category_name",
      "priority": "high|medium|low",
      "rationale": "why this category fits",
      "example_brands": ["brand1", "brand2"]
    }
  ]
}
```

### User Prompt:
```
Analyze this talent for sponsorship opportunities:

Talent: Marcus Johnson
Category: athlete
Market: US
Excluded Categories: alcohol, gambling

Provide:
1. Audience demographic and psychographic summary
2. Key brand affinity themes
3. Example sponsor categories (illustrative)

Consider: audience fit, brand safety, market relevance, and strategic alignment.
```
Note: Categories shown are illustrative outputs for validation purposes.
### Sample Output:
```json
{
  "audience_summary": {
    "demographics": {
      "age_range": "18-34",
      "gender_split": "65% male, 35% female",
      "location": "US-focused with 20% international following"
    },
    "psychographics": {
      "interests": ["fitness", "sports", "wellness", "lifestyle", "motivation"],
      "values": ["hard work", "authenticity", "community", "health"]
    },
    "size_estimate": "mid six-figure engaged audience (illustrative)"
  },
  "brand_affinity_themes": {
    "themes": [
      "Performance & Excellence",
      "Health & Wellness",
      "Community & Inspiration",
      "Authentic Storytelling"
    ],
    "rationale": "Marcus's athletic journey resonates with audiences seeking motivation and performance improvement. His focus on wellness and community creates strong alignment with brands targeting health-conscious, aspirational consumers."
  },
  
  "sponsor_categories": [
    {
      "category": "Sportswear & Apparel",
      "priority": "high",
      "rationale": "Natural fit for athletic talent. High audience engagement with product demonstrations and lifestyle content.",
      "example_brands": ["Nike", "Adidas", "Under Armour", "Lululemon"]
    },
    {
      "category": "Nutrition & Supplements",
      "priority": "high",
      "rationale": "Strong alignment with fitness audience. Athletes are trusted voices for performance nutrition.",
      "example_brands": ["Gatorade", "Premier Protein", "GNC", "Optimum Nutrition"]
    },
    {
      "category": "Fitness Technology",
      "priority": "high",
      "rationale": "Tech-savvy audience interested in performance tracking and optimization.",
      "example_brands": ["Apple Watch", "Whoop", "Garmin", "Peloton"]
    },
    {
      "category": "Financial Services",
      "priority": "medium",
      "rationale": "Young professional audience making financial decisions. Opportunity for financial literacy messaging.",
      "example_brands": ["Chase", "American Express", "Robinhood", "SoFi"]
    },
    {
      "category": "Consumer Electronics",
      "priority": "medium",
      "rationale": "High device usage among target demographic. Natural integration in lifestyle content.",
      "example_brands": ["Samsung", "Sony", "Bose", "Apple"]
    },
    {
      "category": "Automotive",
      "priority": "medium",
      "rationale": "Aspirational category for athletic talent. Lifestyle alignment with performance vehicles.",
      "example_brands": ["Toyota", "Ford", "Tesla", "BMW"]
    },
    {
      "category": "Travel & Hospitality",
      "priority": "low",
      "rationale": "Frequent travel creates content opportunities, though less core to athletic identity.",
      "example_brands": ["Marriott", "United Airlines", "Delta", "Airbnb"]
    }
  ]
}
```

---

## 2. Brand Discovery

### Input:
```python
{
  "talent_name": "Marcus Johnson",
  "category": "Sportswear & Apparel",
  "market": "US",
  "limit": 10
}
```

### Sample Output:
```json
{
  "category": "Sportswear & Apparel",
  "brands": [
    {
      "name": "Nike",
      "website": "https://nike.com",
      "market": "Global",
      "confidence": 0.95,
      "fit_rationale": "Premium athletic brand with strong athlete sponsorship history. Excellent audience alignment with a strong history of athlete partnerships."
    },
    {
      "name": "Adidas",
      "website": "https://adidas.com",
      "market": "Global",
      "confidence": 0.93,
      "fit_rationale": "Major competitor to Nike with active athlete sponsorship program. Strong focus on performance and lifestyle."
    },
    {
      "name": "Under Armour",
      "website": "https://underarmour.com",
      "market": "US",
      "confidence": 0.88,
      "fit_rationale": "Performance-focused brand targeting serious athletes. Good fit for Marcus's training content."
    },
    {
      "name": "Lululemon",
      "website": "https://lululemon.com",
      "market": "US",
      "confidence": 0.85,
      "fit_rationale": "Wellness-focused athletic wear expanding into diverse sports. Strong community values align with Marcus."
    },
    {
      "name": "New Balance",
      "website": "https://newbalance.com",
      "market": "US",
      "confidence": 0.82,
      "fit_rationale": "Authentic athletic brand with renewed focus on performance athletes. Growing partnership budget."
    },
    {
      "name": "Puma",
      "website": "https://puma.com",
      "market": "Global",
      "confidence": 0.80,
      "fit_rationale": "Fashion-forward athletic brand seeking diverse athlete partnerships. Good balance of performance and lifestyle."
    },
    {
      "name": "Reebok",
      "website": "https://reebok.com",
      "market": "Global",
      "confidence": 0.78,
      "fit_rationale": "Fitness-focused brand with CrossFit heritage. Strong alignment with training content."
    },
    {
      "name": "ASICS",
      "website": "https://asics.com",
      "market": "Global",
      "confidence": 0.75,
      "fit_rationale": "Performance running brand with athlete sponsorship program. Technical credibility."
    },
    {
      "name": "Gymshark",
      "website": "https://gymshark.com",
      "market": "US",
      "confidence": 0.72,
      "fit_rationale": "Social-first fitness brand popular with younger athletes. Influencer-friendly partnerships."
    },
    {
      "name": "On Running",
      "website": "https://on-running.com",
      "market": "US",
      "confidence": 0.70,
      "fit_rationale": "Premium Swiss running brand expanding US presence. Seeking authentic athlete partnerships."
    }
  ],
  "rationale": "These brands represent a mix of established leaders (Nike, Adidas) and emerging players (Gymshark, On Running) in the sportswear space. All have active sponsorship budgets and align with Marcus's performance-focused content. Confidence scores reflect brand-talent fit, public partnership activity, and strategic timing."
}
```

---

## 3. Outreach Email Generation

### Input:
```python
{
  "talent_name": "Marcus Johnson",
  "talent_category": "athlete",
  "sponsor_category": "Sportswear & Apparel",
  "brand_examples": ["Nike", "Adidas", "Under Armour"],
  "tone": "professional"
}
```

### Sample Output:
```json
{
  "initial_email": "Subject: Partnership Opportunity with Marcus Johnson\n\nHi {{contact_first_name}},\n\nI'm reaching out on behalf of Marcus Johnson, a rising athlete with a highly engaged community of 400K+ followers passionate about fitness, performance, and authentic athletic storytelling.\n\nMarcus's audience demographics align perfectly with {{brand_name}}'s target market: 65% ages 18-34, deeply engaged with performance training content, and actively seeking trusted product recommendations.\n\nWhat makes this partnership unique:\n• 250K+ monthly impressions on training content\n• 8% average engagement rate (3x industry standard)\n• Authentic product integration in daily training routines\n• Proven track record driving high engagement and brand affinity\n\nI'd love to explore how Marcus could authentically represent {{brand_name}} to this highly valuable audience. Are you open to a brief conversation next week?\n\nBest regards,\n[Your Name]\n\nP.S. Happy to share recent campaign performance data and audience insights.",
  
  "personalization_tokens": [
    "{{contact_first_name}}",
    "{{brand_name}}",
    "{{talent_name}}"
  ],
  
  "subject_lines": [
    "Partnership Opportunity with Marcus Johnson",
    "Marcus Johnson x {{brand_name}} Collaboration?",
    "Reaching 400K+ Engaged Athletes for {{brand_name}}",
    "Authentic Athletic Storytelling for {{brand_name}}",
    "Marcus Johnson – Potential Brand Partnership"
  ]
}
```

---

## 4. Reply Classification

### Input:
```python
{
  "email_subject": "Re: Partnership Opportunity with Marcus Johnson",
  "email_body": "Hi! Thanks for reaching out. This sounds interesting. Could you send over more details about Marcus's audience demographics and some examples of past campaigns? We're always looking for authentic athletic partnerships. Let's schedule a call next week to discuss further.\n\nBest,\nSarah",
  "original_outreach": "[Initial email from above]"
}
```

### Sample Output:
```json
{
  "classification": "interested",
  "confidence": 0.92,
  "sentiment": "positive",
  "suggested_next_steps": [
    "Send detailed media kit with audience demographics",
    "Provide 2-3 case studies from past campaigns",
    "Schedule discovery call for next week",
    "Prepare preliminary partnership proposal",
    "Research Sarah's role and decision-making authority"
  ],
  "needs_human_review": true
}
```

### Alternative Response (Not Interested):
```json
{
  "classification": "not_fit",
  "confidence": 0.88,
  "sentiment": "neutral",
  "suggested_next_steps": [
    "Add to nurture list for future opportunities",
    "Mark contact as 'not current fit'",
    "No immediate follow-up required"
  ],
  "needs_human_review": false
}
```

### Alternative Response (Timing Issue):
```json
{
  "classification": "not_now",
  "confidence": 0.85,
  "sentiment": "neutral",
  "suggested_next_steps": [
    "Add to quarterly check-in campaign",
    "Note: Budget allocated for current year",
    "Revisit in future cycle"
  ],
  "needs_human_review": false
}
```

---

## Testing These Prompts

You can test these prompts directly via the API:

```bash
# Test talent intelligence
curl -X POST http://localhost:8000/api/v1/talents/{id}/analyze \
  -H "X-API-Key: your-key" \
  -H "Content-Type: application/json"

# Test brand discovery
curl -X POST http://localhost:8000/api/v1/brands/discover \
  -H "X-API-Key: your-key" \
  -H "Content-Type: application/json" \
  -d '{
    "talent_id": "abc-123",
    "category": "Sportswear & Apparel",
    "limit": 10
  }'

# Test outreach generation
curl -X POST http://localhost:8000/api/v1/campaigns/generate-outreach \
  -H "X-API-Key: your-key" \
  -H "Content-Type: application/json" \
  -d '{
    "talent_id": "abc-123",
    "category": "Sportswear & Apparel",
    "brand_examples": ["Nike", "Adidas"],
    "tone": "professional"
  }'
```

---

## Prompt Engineering Tips

1. **Be Specific**: Include exact output format requirements
2. **Use Examples**: Show desired structure in system prompts
3. **Validate JSON**: Always request valid JSON responses
4. **Set Temperature**: Use 0.7 for creative content, 0.3 for structured data
5. **Handle Errors**: Parse responses defensively with try-catch
6. **Iterate**: Test prompts with various inputs, refine based on outputs

---

