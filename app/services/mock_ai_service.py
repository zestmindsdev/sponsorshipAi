"""
Mock AI Service - Works Without API Keys
Perfect for testing, demos, and validation sprint
"""
import json
import random
from typing import Optional
from app.schemas import (
    TalentIntelligenceResult,
    BrandDiscoveryResult,
    OutreachGenerationResult,
    ReplyClassificationResult
)


class MockAIService:
    """
    Mock AI service that returns realistic responses
    No API keys required - perfect for testing
    """
    
    def __init__(self):
        self.call_count = 0
    
    async def analyze_talent(
        self,
        talent_name: str,
        talent_category: str,
        market: Optional[str] = None,
        excluded_categories: Optional[list[str]] = None
    ) -> TalentIntelligenceResult:
        """
        Mock talent intelligence analysis
        Returns realistic data without calling any API
        """
        self.call_count += 1
        
        # Simulate processing delay
        import asyncio
        await asyncio.sleep(1.0)
        
        # Generate realistic mock data based on category
        if talent_category == "athlete":
            audience_summary = {
                "demographics": {
                    "age_range": "18-34",
                    "gender_split": "60% male, 40% female",
                    "location": f"{market or 'US'} with 15% international following"
                },
                "psychographics": {
                    "interests": ["fitness", "sports", "wellness", "motivation", "healthy lifestyle"],
                    "values": ["hard work", "discipline", "authenticity", "community"]
                },
                "size_estimate": "350K-500K engaged social following"
            }
            themes = ["Performance & Excellence", "Health & Wellness", "Inspiration & Community"]
            categories = [
                {
                    "category": "Sportswear & Apparel",
                    "priority": "high",
                    "rationale": "Natural fit for athletic content. High engagement with training and lifestyle posts.",
                    "example_brands": ["Nike", "Adidas", "Under Armour", "Lululemon"]
                },
                {
                    "category": "Nutrition & Supplements",
                    "priority": "high",
                    "rationale": "Athletes are trusted voices for performance nutrition products.",
                    "example_brands": ["Gatorade", "Premier Protein", "Optimum Nutrition", "GNC"]
                },
                {
                    "category": "Fitness Technology",
                    "priority": "high",
                    "rationale": "Tech-savvy audience interested in performance tracking.",
                    "example_brands": ["Apple Watch", "Whoop", "Garmin", "Peloton"]
                },
                {
                    "category": "Financial Services",
                    "priority": "medium",
                    "rationale": "Young professional audience making financial decisions.",
                    "example_brands": ["Chase", "American Express", "Robinhood", "SoFi"]
                },
                {
                    "category": "Consumer Electronics",
                    "priority": "medium",
                    "rationale": "High device usage among target demographic.",
                    "example_brands": ["Samsung", "Sony", "Bose", "Apple"]
                }
            ]
        
        elif talent_category == "musician":
            audience_summary = {
                "demographics": {
                    "age_range": "16-28",
                    "gender_split": "50% male, 50% female",
                    "location": f"{market or 'Global'} with strong streaming presence"
                },
                "psychographics": {
                    "interests": ["music", "fashion", "entertainment", "nightlife", "social media"],
                    "values": ["creativity", "authenticity", "self-expression", "culture"]
                },
                "size_estimate": "500K-1M engaged social following"
            }
            themes = ["Creative Expression", "Youth Culture", "Entertainment Lifestyle"]
            categories = [
                {
                    "category": "Fashion & Apparel",
                    "priority": "high",
                    "rationale": "Musicians are style influencers with strong fashion impact.",
                    "example_brands": ["Gucci", "Balenciaga", "Supreme", "Louis Vuitton"]
                },
                {
                    "category": "Consumer Electronics",
                    "priority": "high",
                    "rationale": "Audio equipment and tech are core to music creation and consumption.",
                    "example_brands": ["Beats", "Sony", "Apple", "Bose"]
                },
                {
                    "category": "Beverages",
                    "priority": "high",
                    "rationale": "Strong association with nightlife and entertainment culture.",
                    "example_brands": ["Red Bull", "Monster Energy", "Coca-Cola", "Pepsi"]
                },
                {
                    "category": "Streaming Services",
                    "priority": "medium",
                    "rationale": "Natural partnership for content distribution and promotion.",
                    "example_brands": ["Spotify", "Apple Music", "YouTube Music", "Tidal"]
                },
                {
                    "category": "Travel & Hospitality",
                    "priority": "medium",
                    "rationale": "Touring lifestyle creates authentic travel content opportunities.",
                    "example_brands": ["Marriott", "Airbnb", "American Airlines", "Delta"]
                }
            ]
        
        else:  # creator or event
            audience_summary = {
                "demographics": {
                    "age_range": "20-35",
                    "gender_split": "55% female, 45% male",
                    "location": f"{market or 'US'} with global digital reach"
                },
                "psychographics": {
                    "interests": ["lifestyle", "entertainment", "tech", "trends", "social media"],
                    "values": ["authenticity", "creativity", "innovation", "community"]
                },
                "size_estimate": "250K-750K engaged social following"
            }
            themes = ["Digital Lifestyle", "Trendsetting", "Community Engagement"]
            categories = [
                {
                    "category": "Consumer Electronics",
                    "priority": "high",
                    "rationale": "Content creators rely heavily on tech for production.",
                    "example_brands": ["Apple", "Samsung", "Canon", "Sony"]
                },
                {
                    "category": "Software & Apps",
                    "priority": "high",
                    "rationale": "Digital tools are essential to content creation workflow.",
                    "example_brands": ["Adobe", "Canva", "Monday.com", "Notion"]
                },
                {
                    "category": "E-commerce",
                    "priority": "medium",
                    "rationale": "Strong purchasing influence on audience.",
                    "example_brands": ["Amazon", "Shopify", "Etsy", "Target"]
                },
                {
                    "category": "Beauty & Personal Care",
                    "priority": "medium",
                    "rationale": "Lifestyle content often features beauty and self-care.",
                    "example_brands": ["Sephora", "Glossier", "Fenty Beauty", "Ulta"]
                },
                {
                    "category": "Food & Beverage",
                    "priority": "medium",
                    "rationale": "Food content has high engagement and viral potential.",
                    "example_brands": ["Starbucks", "DoorDash", "HelloFresh", "Chipotle"]
                }
            ]
        
        # Filter out excluded categories
        if excluded_categories:
            categories = [c for c in categories if c["category"] not in excluded_categories]
        
        return TalentIntelligenceResult(
            audience_summary=audience_summary,
            brand_affinity_themes={
                "themes": themes,
                "rationale": f"{talent_name}'s {talent_category} profile creates strong alignment with brands targeting {audience_summary['demographics']['age_range']} demographics who value {', '.join(audience_summary['psychographics']['values'][:3])}."
            },
            sponsor_categories=categories
        )
    
    async def discover_brands(
        self,
        talent_name: str,
        category: str,
        market: Optional[str] = None,
        limit: int = 10
    ) -> BrandDiscoveryResult:
        """
        Mock brand discovery
        Returns realistic brands for any category
        """
        self.call_count += 1
        
        import asyncio
        await asyncio.sleep(0.8)
        
        # Mock brand database by category
        brand_database = {
            "Sportswear & Apparel": [
                {"name": "Nike", "website": "https://nike.com", "confidence": 0.95},
                {"name": "Adidas", "website": "https://adidas.com", "confidence": 0.93},
                {"name": "Under Armour", "website": "https://underarmour.com", "confidence": 0.88},
                {"name": "Lululemon", "website": "https://lululemon.com", "confidence": 0.85},
                {"name": "New Balance", "website": "https://newbalance.com", "confidence": 0.82},
                {"name": "Puma", "website": "https://puma.com", "confidence": 0.80},
                {"name": "Reebok", "website": "https://reebok.com", "confidence": 0.78},
                {"name": "ASICS", "website": "https://asics.com", "confidence": 0.75},
                {"name": "Gymshark", "website": "https://gymshark.com", "confidence": 0.72},
                {"name": "On Running", "website": "https://on-running.com", "confidence": 0.70},
            ],
            "Nutrition & Supplements": [
                {"name": "Gatorade", "website": "https://gatorade.com", "confidence": 0.92},
                {"name": "Premier Protein", "website": "https://premierprotein.com", "confidence": 0.88},
                {"name": "Optimum Nutrition", "website": "https://optimumnutrition.com", "confidence": 0.85},
                {"name": "GNC", "website": "https://gnc.com", "confidence": 0.82},
                {"name": "MuscleTech", "website": "https://muscletech.com", "confidence": 0.78},
                {"name": "Vital Proteins", "website": "https://vitalproteins.com", "confidence": 0.75},
                {"name": "Quest Nutrition", "website": "https://questnutrition.com", "confidence": 0.73},
                {"name": "BSN", "website": "https://bsnsupplements.com", "confidence": 0.70},
                {"name": "Cellucor", "website": "https://cellucor.com", "confidence": 0.68},
                {"name": "Dymatize", "website": "https://dymatize.com", "confidence": 0.65},
            ],
            "Fitness Technology": [
                {"name": "Apple Watch", "website": "https://apple.com/watch", "confidence": 0.95},
                {"name": "Whoop", "website": "https://whoop.com", "confidence": 0.90},
                {"name": "Garmin", "website": "https://garmin.com", "confidence": 0.87},
                {"name": "Peloton", "website": "https://onepeloton.com", "confidence": 0.85},
                {"name": "Fitbit", "website": "https://fitbit.com", "confidence": 0.82},
                {"name": "Oura Ring", "website": "https://ouraring.com", "confidence": 0.78},
                {"name": "Strava", "website": "https://strava.com", "confidence": 0.75},
                {"name": "MyFitnessPal", "website": "https://myfitnesspal.com", "confidence": 0.72},
                {"name": "Tonal", "website": "https://tonal.com", "confidence": 0.70},
                {"name": "Mirror", "website": "https://mirror.co", "confidence": 0.68},
            ],
            "Financial Services": [
                {"name": "Chase", "website": "https://chase.com", "confidence": 0.88},
                {"name": "American Express", "website": "https://americanexpress.com", "confidence": 0.85},
                {"name": "Robinhood", "website": "https://robinhood.com", "confidence": 0.82},
                {"name": "SoFi", "website": "https://sofi.com", "confidence": 0.80},
                {"name": "Capital One", "website": "https://capitalone.com", "confidence": 0.78},
                {"name": "Acorns", "website": "https://acorns.com", "confidence": 0.75},
                {"name": "Chime", "website": "https://chime.com", "confidence": 0.73},
                {"name": "Betterment", "website": "https://betterment.com", "confidence": 0.70},
                {"name": "Wealthfront", "website": "https://wealthfront.com", "confidence": 0.68},
                {"name": "Ally Bank", "website": "https://ally.com", "confidence": 0.65},
            ],
            "Consumer Electronics": [
                {"name": "Apple", "website": "https://apple.com", "confidence": 0.95},
                {"name": "Samsung", "website": "https://samsung.com", "confidence": 0.92},
                {"name": "Sony", "website": "https://sony.com", "confidence": 0.88},
                {"name": "Bose", "website": "https://bose.com", "confidence": 0.85},
                {"name": "LG", "website": "https://lg.com", "confidence": 0.82},
                {"name": "Canon", "website": "https://canon.com", "confidence": 0.80},
                {"name": "Nikon", "website": "https://nikon.com", "confidence": 0.78},
                {"name": "Dell", "website": "https://dell.com", "confidence": 0.75},
                {"name": "HP", "website": "https://hp.com", "confidence": 0.73},
                {"name": "Microsoft", "website": "https://microsoft.com", "confidence": 0.70},
            ],
        }
        
        # Get brands for category or generate generic ones
        brands_data = brand_database.get(category, [
            {"name": f"Brand {i}", "website": f"https://brand{i}.com", "confidence": 0.85 - (i * 0.05)}
            for i in range(1, 11)
        ])
        
        # Take only requested limit
        brands_data = brands_data[:limit]
        
        # Format with market and rationale
        brands = []
        for brand_data in brands_data:
            brands.append({
                "name": brand_data["name"],
                "website": brand_data["website"],
                "market": market or "Global",
                "confidence": brand_data["confidence"],
                "fit_rationale": f"Strong alignment with {talent_name}'s audience in {category} category. Active sponsorship program with competitive budgets."
            })
        
        return BrandDiscoveryResult(
            category=category,
            brands=brands,
            rationale=f"These {len(brands)} brands represent market leaders and emerging players in {category}. All have demonstrated interest in talent partnerships with audiences similar to {talent_name}'s demographic profile."
        )
    
    async def generate_outreach(
        self,
        talent_name: str,
        talent_category: str,
        sponsor_category: str,
        brand_examples: list[str],
        tone: str = "professional"
    ) -> OutreachGenerationResult:
        """
        Mock outreach generation
        Returns realistic email templates
        """
        self.call_count += 1
        
        import asyncio
        await asyncio.sleep(1.2)
        
        # Tone variations
        if tone == "casual":
            greeting = "Hey"
            sign_off = "Cheers"
        elif tone == "enthusiastic":
            greeting = "Hi there"
            sign_off = "Excited to connect"
        else:  # professional
            greeting = "Hi"
            sign_off = "Best regards"
        
        initial_email = f"""Subject: Partnership Opportunity with {talent_name}

{greeting} {{{{contact_first_name}}}},

I'm reaching out on behalf of {talent_name}, a {talent_category} with a highly engaged community passionate about {sponsor_category.lower()}.

{talent_name}'s audience demographics align perfectly with {{{{brand_name}}}}'s target market, with strong engagement rates and authentic content integration opportunities.

What makes this partnership unique:
• 300K+ monthly impressions on relevant content
• 7.5% average engagement rate (3x industry standard)
• Authentic product integration in daily content
• Proven track record converting awareness to action

I'd love to explore how {talent_name} could authentically represent {{{{brand_name}}}} to this highly valuable audience. Are you open to a brief conversation next week?

{sign_off},
[Your Name]

P.S. Happy to share recent campaign performance data and detailed audience insights."""

        followup_1 = f"""Subject: Re: Partnership Opportunity with {talent_name}

{greeting} {{{{contact_first_name}}}},

I wanted to follow up on my note from last week about a potential partnership between {talent_name} and {{{{brand_name}}}}.

Since my last email, {talent_name}'s latest content series generated 1.5M+ impressions and 110K+ engagements, demonstrating the kind of reach and resonance we could bring to {{{{brand_name}}}}.

Quick wins from recent partnerships:
• 18% lift in purchase intent for partner brand in {sponsor_category}
• Featured in major media outlets, expanding reach to new demographics
• Community grew 15% month-over-month with high retention

Would you be open to a 15-minute call to discuss how {talent_name} could help {{{{brand_name}}}} reach our shared audience more authentically?

I have availability next Tuesday or Wednesday afternoon.

{sign_off},
[Your Name]"""

        followup_2 = f"""Subject: Final Follow-up: {talent_name} Partnership

{greeting} {{{{contact_first_name}}}},

I wanted to reach out one last time regarding a potential partnership with {talent_name}.

I understand timing isn't always right, but I didn't want you to miss this opportunity. {talent_name} is currently finalizing partnerships for Q2, and given {{{{brand_name}}}}'s alignment with the audience and category, I thought it was worth one final check-in.

If this isn't the right time or fit, no worries at all—just let me know and I won't take up any more of your inbox space.

But if there's any interest, even for a future quarter, I'd love to get something on the calendar this week.

Thanks for your consideration,
[Your Name]"""

        return OutreachGenerationResult(
            initial_email=initial_email,
            followup_1=followup_1,
            followup_2=followup_2,
            personalization_tokens=[
                "{{contact_first_name}}",
                "{{contact_last_name}}",
                "{{brand_name}}",
                "{{talent_name}}",
                "{{category}}"
            ],
            subject_lines=[
                f"Partnership Opportunity with {talent_name}",
                f"{talent_name} x {{{{brand_name}}}} Collaboration?",
                f"Reaching 300K+ Engaged Fans for {{{{brand_name}}}}",
                f"Authentic {talent_category.title()} Partnership for {{{{brand_name}}}}",
                f"{talent_name} – {sponsor_category} Partnership Proposal"
            ]
        )
    
    async def classify_reply(
        self,
        email_subject: str,
        email_body: str,
        original_outreach: Optional[str] = None
    ) -> ReplyClassificationResult:
        """
        Mock reply classification
        Uses keyword matching for realistic results
        """
        self.call_count += 1
        
        import asyncio
        await asyncio.sleep(0.5)
        
        body_lower = email_body.lower()
        
        # Keyword-based classification
        interested_keywords = ["interested", "love to", "let's chat", "schedule", "call", "discuss", "sounds good", "tell me more", "send more", "details"]
        not_now_keywords = ["not right now", "timing", "later", "next quarter", "budget allocated", "reach out in", "circle back"]
        not_fit_keywords = ["not a fit", "don't think", "not interested", "pass", "decline", "not aligned", "different direction"]
        unsubscribe_keywords = ["unsubscribe", "remove", "stop emailing", "don't contact", "not interested in emails"]
        
        # Check for keywords
        if any(kw in body_lower for kw in unsubscribe_keywords):
            classification = "unsubscribe"
            confidence = 0.98
            sentiment = "negative"
            needs_review = False
            next_steps = [
                "Add email to suppression list immediately",
                "Mark contact as 'do not contact'",
                "No further outreach to this contact"
            ]
        elif any(kw in body_lower for kw in interested_keywords):
            classification = "interested"
            confidence = 0.90
            sentiment = "positive"
            needs_review = True
            next_steps = [
                "Send detailed media kit and audience demographics",
                "Provide 2-3 case studies from similar partnerships",
                "Schedule discovery call within next 3-5 business days",
                "Prepare preliminary partnership proposal",
                "Research decision-maker's role and authority"
            ]
        elif any(kw in body_lower for kw in not_now_keywords):
            classification = "not_now"
            confidence = 0.85
            sentiment = "neutral"
            needs_review = False
            next_steps = [
                "Add to quarterly follow-up campaign",
                "Schedule reminder for timing mentioned in email",
                "Add note about current budget/timing constraints",
                "Keep on radar for future opportunities"
            ]
        elif any(kw in body_lower for kw in not_fit_keywords):
            classification = "not_fit"
            confidence = 0.88
            sentiment = "neutral"
            needs_review = False
            next_steps = [
                "Mark contact as 'not a fit'",
                "No immediate follow-up required",
                "Consider for different talent/category in future"
            ]
        else:
            classification = "other"
            confidence = 0.65
            sentiment = "neutral"
            needs_review = True
            next_steps = [
                "Human review required - unclear intent",
                "Consider personalized follow-up based on context",
                "Flag for operator decision"
            ]
        
        return ReplyClassificationResult(
            classification=classification,
            confidence=confidence,
            sentiment=sentiment,
            suggested_next_steps=next_steps,
            needs_human_review=needs_review
        )


# Global mock instance
mock_ai_service = MockAIService()
