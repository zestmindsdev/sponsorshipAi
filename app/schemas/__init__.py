"""
Pydantic Schemas for API Request/Response Validation
Senior-level implementation with proper validation rules
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr, HttpUrl, field_validator


# ========== TALENT SCHEMAS ==========

class TalentBase(BaseModel):
    """Base talent schema"""
    name: str = Field(..., min_length=1, max_length=255)
    category: str = Field(..., pattern="^(athlete|musician)$")
    market: Optional[str] = Field(None, max_length=100)
    excluded_categories: Optional[list[str]] = None
    current_sponsors: Optional[list[str]] = None


class TalentCreate(TalentBase):
    """Schema for creating a talent"""
    pass


class TalentUpdate(BaseModel):
    """Schema for updating a talent"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    category: Optional[str] = Field(None, pattern="^(athlete|musician)$")
    market: Optional[str] = Field(None, max_length=100)
    status: Optional[str] = Field(None, pattern="^(active|inactive|archived)$")
    excluded_categories: Optional[list[str]] = None
    current_sponsors: Optional[list[str]] = None


class TalentIntelligenceResult(BaseModel):
    """AI-generated intelligence about a talent"""
    audience_summary: dict = Field(..., description="Demographic and psychographic summary")
    brand_affinity_themes: dict = Field(..., description="Key themes for brand alignment")
    sponsor_categories: list[dict] = Field(..., description="Recommended sponsor categories with rationale")


class Talent(TalentBase):
    """Complete talent schema (response)"""
    id: UUID
    status: str
    intelligence_status: str
    audience_summary: Optional[dict] = None
    brand_affinity_themes: Optional[dict] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


# ========== BRAND SCHEMAS ==========

class BrandBase(BaseModel):
    """Base brand schema"""
    name: str = Field(..., min_length=1, max_length=255)
    category: str = Field(..., max_length=100)
    website: Optional[HttpUrl] = None
    market: Optional[str] = Field(None, max_length=100)


class BrandCreate(BrandBase):
    """Schema for creating a brand"""
    discovery_source: Optional[str] = Field(None, pattern="^(ai_generated|manual|imported)$")
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0)


class BrandDiscoveryResult(BaseModel):
    """AI-generated brand discovery results"""
    category: str
    brands: list[dict] = Field(..., description="List of discovered brands with metadata")
    rationale: str = Field(..., description="Why these brands fit this category")


class Brand(BrandBase):
    """Complete brand schema (response)"""
    id: UUID
    discovery_source: Optional[str] = None
    confidence_score: Optional[float] = None
    status: str
    is_blacklisted: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


# ========== CONTACT SCHEMAS ==========

class ContactBase(BaseModel):
    """Base contact schema"""
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    email: EmailStr
    title: Optional[str] = Field(None, max_length=255)
    department: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=50)
    linkedin_url: Optional[HttpUrl] = None


class ContactEnrichmentRequest(BaseModel):
    """Request to enrich contacts for a brand"""
    brand_id: UUID
    roles: list[str] = Field(
        default=["CMO", "Head of Partnerships", "Head of Sponsorship", "Brand Director"],
        description="Target roles to search for"
    )
    limit: int = Field(default=5, ge=1, le=20, description="Max contacts to find")


class ContactEnrichmentResult(BaseModel):
    """Result from contact enrichment"""
    brand_id: UUID
    contacts_found: int
    contacts: list[dict]
    enrichment_source: str
    credits_used: int


class Contact(ContactBase):
    """Complete contact schema (response)"""
    id: UUID
    brand_id: UUID
    enrichment_source: Optional[str] = None
    enrichment_confidence: Optional[float] = None
    enrichment_date: Optional[datetime] = None
    email_valid: bool
    email_verification_status: Optional[str] = None
    is_suppressed: bool
    suppression_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


# ========== CAMPAIGN SCHEMAS ==========

class CampaignBase(BaseModel):
    """Base campaign schema"""
    name: str = Field(..., min_length=1, max_length=255)
    category: Optional[str] = Field(None, max_length=100)
    send_from_email: Optional[EmailStr] = None
    send_from_name: Optional[str] = Field(None, max_length=255)
    daily_send_limit: int = Field(default=100, ge=1, le=1000)


class CampaignCreate(CampaignBase):
    """Schema for creating a campaign"""
    talent_id: UUID


class OutreachGenerationRequest(BaseModel):
    """Request to generate outreach templates"""
    talent_id: UUID
    category: str
    brand_examples: list[str] = Field(..., min_items=1, max_items=5)
    tone: str = Field(default="professional", pattern="^(professional|casual|enthusiastic)$")


class OutreachGenerationResult(BaseModel):
    """AI-generated outreach templates"""
    initial_email: str
    # followup_1: str
    # followup_2: str
    personalization_tokens: list[str]
    subject_lines: list[str]


class CampaignApproval(BaseModel):
    """Campaign approval request"""
    approved: bool
    approved_by: str = Field(..., min_length=1)
    notes: Optional[str] = None


class Campaign(CampaignBase):
    """Complete campaign schema (response)"""
    id: UUID
    talent_id: UUID
    email_template_initial: Optional[str] = None
    # email_template_followup_1: Optional[str] = None
    # email_template_followup_2: Optional[str] = None
    status: str
    approval_status: str
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    # total_sent: int
    # total_delivered: int
    # total_opened: int
    # total_replied: int
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


# ========== REPLY SCHEMAS ==========

class ReplyClassificationResult(BaseModel):
    """AI-generated reply classification"""
    classification: str = Field(..., pattern="^(interested|not_now|not_fit|unsubscribe|other)$")
    # confidence: float = Field(..., ge=0.0, le=1.0)
    # sentiment: str = Field(..., pattern="^(positive|neutral|negative)$")
    suggested_next_steps: list[str]
    needs_human_review: bool


class Reply(BaseModel):
    """Complete reply schema (response)"""
    id: UUID
    send_event_id: UUID
    contact_id: UUID
    subject: Optional[str] = None
    body: Optional[str] = None
    received_at: datetime
    classification: Optional[str] = None
    # classification_confidence: Optional[float] = None
    # sentiment: Optional[str] = None
    needs_human_review: bool
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    suggested_next_steps: Optional[list[str]] = None
    created_at: datetime
    
    model_config = {"from_attributes": True}


# ========== LEAD SCHEMAS ==========

class LeadCreate(BaseModel):
    """Schema for creating a lead"""
    talent_id: UUID
    brand_id: UUID
    contact_id: UUID
    reply_id: Optional[UUID] = None
    priority: str = Field(default="medium", pattern="^(low|medium|high)$")
    # estimated_value: Optional[float] = Field(None, ge=0)
    # currency: str = Field(default="USD", max_length=3)


class LeadUpdate(BaseModel):
    """Schema for updating a lead"""
    stage: Optional[str] = Field(None, pattern="^(new|contacted|negotiating|proposal_sent|won|lost)$")
    priority: Optional[str] = Field(None, pattern="^(low|medium|high)$")
    # estimated_value: Optional[float] = Field(None, ge=0)
    # assigned_to: Optional[str] = None
    notes: Optional[str] = None
    # next_action: Optional[str] = None
    # next_action_date: Optional[datetime] = None


class Lead(BaseModel):
    """Complete lead schema (response)"""
    id: UUID
    talent_id: UUID
    brand_id: UUID
    contact_id: UUID
    reply_id: Optional[UUID] = None
    stage: str
    priority: str
    # estimated_value: Optional[float] = None
    # currency: str
    # assigned_to: Optional[str] = None
    # assigned_at: Optional[datetime] = None
    notes: Optional[str] = None
    # next_action: Optional[str] = None
    # next_action_date: Optional[datetime] = None
    # closed_at: Optional[datetime] = None
    # closed_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


# ========== WEBHOOK SCHEMAS ==========

# class KitWebhookEvent(BaseModel):
#     """Kit.com webhook event"""
#     event_type: str = Field(..., pattern="^(email.delivered|email.opened|email.replied|email.bounced)$")
#     message_id: str
#     subscriber_email: EmailStr
#     occurred_at: datetime
#     metadata: Optional[dict] = None


# class MakeWebhookTrigger(BaseModel):
#     """Make.com webhook trigger"""
#     trigger_type: str
#     entity_type: str
#     entity_id: UUID
#     action: str
#     metadata: Optional[dict] = None


# ========== API RESPONSE WRAPPERS ==========

class SuccessResponse(BaseModel):
    """Standard success response"""
    success: bool = True
    message: str
    data: Optional[dict] = None


class ErrorResponse(BaseModel):
    """Standard error response"""
    success: bool = False
    error: str
    details: Optional[dict] = None


class PaginatedResponse(BaseModel):
    """Paginated list response"""
    items: list
    total: int
    page: int
    page_size: int
    pages: int


# Export all schemas
__all__ = [
    # Talent
    "TalentBase", "TalentCreate", "TalentUpdate", "TalentIntelligenceResult", "Talent",
    # Brand
    "BrandBase", "BrandCreate", "BrandDiscoveryResult", "Brand",
    # Contact
    "ContactBase", "ContactEnrichmentRequest", "ContactEnrichmentResult", "Contact",
    # Campaign
    "CampaignBase", "CampaignCreate", "OutreachGenerationRequest", "OutreachGenerationResult", "CampaignApproval", "Campaign",
    # Reply
    "ReplyClassificationResult", "Reply",
    # Lead
    "LeadCreate", "LeadUpdate", "Lead",
    # Webhooks
    "KitWebhookEvent", "MakeWebhookTrigger",
    # Responses
    "SuccessResponse", "ErrorResponse", "PaginatedResponse",
]
