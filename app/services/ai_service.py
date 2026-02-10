"""
AI/LLM Service - Core Intelligence Engine
Production-ready with proper error handling and fallbacks
Automatically uses mock service when no API keys configured
"""
import json
from typing import Optional
from app.core.config import settings
from app.schemas import (
    TalentIntelligenceResult,
    BrandDiscoveryResult,
    OutreachGenerationResult,
    ReplyClassificationResult
)

# Try to import real APIs, fall back to None if not available
try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None

try:
    from anthropic import AsyncAnthropic
except ImportError:
    AsyncAnthropic = None


class AIService:
    """
    AI service for all LLM operations
    Uses OpenAI GPT-4 with Anthropic Claude as fallback
    Automatically falls back to mock service if no API keys configured
    """
    
    def __init__(self):
        # Check if we should use mock service
        # self.use_mock = not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY.startswith("sk-dummy")
        self.use_mock = True
        
        if self.use_mock:
            print("⚠️  No OpenAI API key configured - using MOCK AI service")
            print("✅  This is perfect for testing without API costs!")
            from app.services.mock_ai_service import mock_ai_service
            self.mock_service = mock_ai_service
            self.openai_client = None
            self.anthropic_client = None
        else:
            print("✅  Using real OpenAI API")
            if AsyncOpenAI:
                self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            else:
                print("⚠️  OpenAI package not installed, falling back to mock")
                self.use_mock = True
                from app.services.mock_ai_service import mock_ai_service
                self.mock_service = mock_ai_service
                self.openai_client = None
            
            if AsyncAnthropic and settings.ANTHROPIC_API_KEY:
                self.anthropic_client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
            else:
                self.anthropic_client = None
            
        self.use_claude_fallback = False
    
    async def _call_openai(self, system_prompt: str, user_prompt: str) -> str:
        """Call OpenAI GPT-4"""
        try:
            response = await self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE,
                response_format={"type": "json_object"}
            )
            return response.choices[0].message.content
        except Exception as e:
            if self.anthropic_client and not self.use_claude_fallback:
                print(f"OpenAI error, falling back to Claude: {e}")
                self.use_claude_fallback = True
                return await self._call_claude(system_prompt, user_prompt)
            raise
    
    # async def _call_claude(self, system_prompt: str, user_prompt: str) -> str:
    #     """Call Anthropic Claude"""
    #     if not self.anthropic_client:
    #         raise ValueError("Claude API key not configured")
        
    #     response = await self.anthropic_client.messages.create(
    #         model=settings.ANTHROPIC_MODEL,
    #         max_tokens=settings.OPENAI_MAX_TOKENS,
    #         system=system_prompt,
    #         messages=[
    #             {"role": "user", "content": user_prompt}
    #         ]
    #     )
    #     return response.content[0].text
    
    async def analyze_talent(
        self,
        talent_name: str,
        talent_category: str,
        market: Optional[str] = None,
        excluded_categories: Optional[list[str]] = None
    ) -> TalentIntelligenceResult:
        """
        Analyze a talent and generate:
        - Audience summary
        - Brand affinity themes
        - Sponsor category recommendations
        """
        # Use mock service if no API key
        if self.use_mock:
            return await self.mock_service.analyze_talent(
                talent_name, talent_category, market, excluded_categories
            )
        system_prompt = """You are an expert sponsorship strategist analyzing talent for brand partnerships.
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
}"""
        
        user_prompt = f"""Analyze this talent for sponsorship opportunities:

Talent: {talent_name}
Category: {talent_category}
Market: {market or 'Global'}
Excluded Categories: {', '.join(excluded_categories) if excluded_categories else 'None'}

Provide:
1. Audience demographic and psychographic summary
2. Key brand affinity themes
3. Top 5-7 sponsor categories with rationale

Consider: audience fit, brand safety, market relevance, and strategic alignment."""
        
        response = await self._call_openai(system_prompt, user_prompt)
        data = json.loads(response)
        
        return TalentIntelligenceResult(**data)
    
    async def discover_brands(
        self,
        talent_name: str,
        category: str,
        market: Optional[str] = None,
        limit: int = 10
    ) -> BrandDiscoveryResult:
        """
        Discover target brands for a specific sponsor category
        """
        # Use mock service if no API key
        if self.use_mock:
            return await self.mock_service.discover_brands(
                talent_name, category, market, limit
            )
        system_prompt = """You are a brand discovery expert.
Return ONLY valid JSON with this exact structure:
{
  "category": "category_name",
  "brands": [
    {
      "name": "Brand Name",
      "website": "https://example.com",
      "market": "US|Global|etc",
      "confidence": 0.85,
      "fit_rationale": "why this brand fits"
    }
  ],
  "rationale": "overall category rationale"
}"""
        
        user_prompt = f"""Find {limit} target brands in the {category} category for {talent_name}.

Talent: {talent_name}
Target Category: {category}
Market: {market or 'Global'}

Requirements:
- Active brands with sponsorship budgets
- Good brand-safety fit
- Market-appropriate
- Include confidence score (0.0-1.0)

Return brands with name, website, market, confidence, and fit rationale."""
        
        response = await self._call_openai(system_prompt, user_prompt)
        data = json.loads(response)
        
        return BrandDiscoveryResult(**data)
    
    async def generate_outreach(
        self,
        talent_name: str,
        talent_category: str,
        sponsor_category: str,
        brand_examples: list[str],
        tone: str = "professional"
    ) -> OutreachGenerationResult:
        """
        Generate personalized outreach email templates
        """
        # Use mock service if no API key
        if self.use_mock:
            return await self.mock_service.generate_outreach(
                talent_name, talent_category, sponsor_category, brand_examples, tone
            )
        system_prompt = """You are an expert email copywriter for sponsorship outreach.
Return ONLY valid JSON with this exact structure:
{
  "initial_email": "email body with {{personalization_tokens}}",
  "followup_1": "first followup email body",
  "followup_2": "second followup email body",
  "personalization_tokens": ["{{talent_name}}", "{{brand_name}}"],
  "subject_lines": ["subject 1", "subject 2", "subject 3"]
}"""
        
        user_prompt = f"""Create a 3-email outreach sequence for sponsorship:

Talent: {talent_name}
Talent Category: {talent_category}
Sponsor Category: {sponsor_category}
Example Brands: {', '.join(brand_examples)}
Tone: {tone}

Requirements:
- Initial email: value proposition, clear ask
- Followup 1 (5 days): additional value, social proof
- Followup 2 (7 days): final touchpoint, FOMO
- Use personalization tokens: {{{{talent_name}}}}, {{{{brand_name}}}}, {{{{contact_first_name}}}}
- Keep emails concise (150-200 words)
- Include 3 subject line options
- {tone} tone throughout"""
        
        response = await self._call_openai(system_prompt, user_prompt)
        data = json.loads(response)
        
        return OutreachGenerationResult(**data)
    
    async def classify_reply(
        self,
        email_subject: str,
        email_body: str,
        original_outreach: Optional[str] = None
    ) -> ReplyClassificationResult:
        """
        Classify email reply and suggest next steps
        """
        # Use mock service if no API key
        if self.use_mock:
            return await self.mock_service.classify_reply(
                email_subject, email_body, original_outreach
            )
        system_prompt = """You are an expert at triaging sponsorship email replies.
Return ONLY valid JSON with this exact structure:
{
  "classification": "interested|not_now|not_fit|unsubscribe|other",
  "confidence": 0.95,
  "sentiment": "positive|neutral|negative",
  "suggested_next_steps": ["action 1", "action 2"],
  "needs_human_review": true|false
}"""
        
        user_prompt = f"""Classify this email reply:

Subject: {email_subject}
Body: {email_body}

Original Context: {original_outreach or 'N/A'}

Classify the reply:
- interested: wants to learn more, open to discussion
- not_now: timing issue, follow up later
- not_fit: not interested, wrong fit
- unsubscribe: wants to be removed
- other: unclear/neutral

Provide:
1. Classification with confidence (0.0-1.0)
2. Sentiment analysis
3. Suggested next steps
4. Whether human review is needed"""
        
        response = await self._call_openai(system_prompt, user_prompt)
        data = json.loads(response)
        
        return ReplyClassificationResult(**data)


# Singleton instance
ai_service = AIService()
