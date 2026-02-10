"""
SQLAlchemy ORM Models
Production-ready with proper relationships and constraints
"""
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4
from sqlalchemy import (
    String, Integer, Numeric, Boolean, Text, DateTime, 
    ARRAY, JSON, ForeignKey, UniqueConstraint, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from app.core.database import Base


class Talent(Base):
    """Core entity: Talents/Athletes/Musicians/Creators/Events"""
    __tablename__ = "talents"
    
    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    market: Mapped[Optional[str]] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(50), default="active")
    
    # Intelligence fields
    intelligence_status: Mapped[str] = mapped_column(String(50), default="pending")
    audience_summary: Mapped[Optional[dict]] = mapped_column(JSON)
    brand_affinity_themes: Mapped[Optional[dict]] = mapped_column(JSON)
    
    # Constraints
    excluded_categories: Mapped[Optional[list[str]]] = mapped_column(ARRAY(Text))
    current_sponsors: Mapped[Optional[list[str]]] = mapped_column(ARRAY(Text))
    
    # Metadata
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_metadata: Mapped[dict] = mapped_column(JSON, default=dict, name="metadata")
    
    # Relationships
    talent_brands: Mapped[list["TalentBrand"]] = relationship(back_populates="talent", cascade="all, delete-orphan")
    campaigns: Mapped[list["Campaign"]] = relationship(back_populates="talent", cascade="all, delete-orphan")
    leads: Mapped[list["Lead"]] = relationship(back_populates="talent", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_talents_status', 'status'),
        Index('idx_talents_intelligence_status', 'intelligence_status'),
    )


class Brand(Base):
    """Brand registry - persistent across talents"""
    __tablename__ = "brands"
    
    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    website: Mapped[Optional[str]] = mapped_column(String(500))
    market: Mapped[Optional[str]] = mapped_column(String(100))
    
    # Discovery metadata
    discovery_source: Mapped[Optional[str]] = mapped_column(String(100))
    confidence_score: Mapped[Optional[float]] = mapped_column(Numeric(3, 2))
    
    # Status
    status: Mapped[str] = mapped_column(String(50), default="active")
    is_blacklisted: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Metadata
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_metadata: Mapped[dict] = mapped_column(JSON, default=dict, name="metadata")
    
    # Relationships
    talent_brands: Mapped[list["TalentBrand"]] = relationship(back_populates="brand", cascade="all, delete-orphan")
    contacts: Mapped[list["Contact"]] = relationship(back_populates="brand", cascade="all, delete-orphan")
    leads: Mapped[list["Lead"]] = relationship(back_populates="brand", cascade="all, delete-orphan")
    
    __table_args__ = (
        UniqueConstraint('name', 'category', name='uq_brand_name_category'),
        Index('idx_brands_category', 'category'),
        Index('idx_brands_status', 'status'),
    )


class TalentBrand(Base):
    """Mapping table: which brands are relevant for which talents"""
    __tablename__ = "talent_brands"
    
    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    talent_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("talents.id", ondelete="CASCADE"), nullable=False)
    brand_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("brands.id", ondelete="CASCADE"), nullable=False)
    
    # Relationship metadata
    relevance_score: Mapped[Optional[float]] = mapped_column(Numeric(3, 2))
    rationale: Mapped[Optional[str]] = mapped_column(Text)
    category: Mapped[Optional[str]] = mapped_column(String(100))
    
    # Status
    status: Mapped[str] = mapped_column(String(50), default="pending")
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    talent: Mapped["Talent"] = relationship(back_populates="talent_brands")
    brand: Mapped["Brand"] = relationship(back_populates="talent_brands")
    
    __table_args__ = (
        UniqueConstraint('talent_id', 'brand_id', name='uq_talent_brand'),
        Index('idx_talent_brands_talent', 'talent_id'),
        Index('idx_talent_brands_brand', 'brand_id'),
    )


class Contact(Base):
    """Decision-maker contacts at brands"""
    __tablename__ = "contacts"
    
    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    brand_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("brands.id", ondelete="CASCADE"), nullable=False)
    
    # Contact details
    first_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[Optional[str]] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    title: Mapped[Optional[str]] = mapped_column(String(255))
    department: Mapped[Optional[str]] = mapped_column(String(100))
    phone: Mapped[Optional[str]] = mapped_column(String(50))
    linkedin_url: Mapped[Optional[str]] = mapped_column(String(500))
    
    # Enrichment metadata
    enrichment_source: Mapped[Optional[str]] = mapped_column(String(50))
    enrichment_confidence: Mapped[Optional[float]] = mapped_column(Numeric(3, 2))
    enrichment_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Email validation
    email_valid: Mapped[bool] = mapped_column(Boolean, default=True)
    email_verification_status: Mapped[Optional[str]] = mapped_column(String(50))
    
    # Suppression
    is_suppressed: Mapped[bool] = mapped_column(Boolean, default=False)
    suppression_reason: Mapped[Optional[str]] = mapped_column(Text)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_metadata: Mapped[dict] = mapped_column(JSON, default=dict, name="metadata")
    
    # Relationships
    brand: Mapped["Brand"] = relationship(back_populates="contacts")
    send_events: Mapped[list["SendEvent"]] = relationship(back_populates="contact", cascade="all, delete-orphan")
    replies: Mapped[list["Reply"]] = relationship(back_populates="contact", cascade="all, delete-orphan")
    leads: Mapped[list["Lead"]] = relationship(back_populates="contact", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_contacts_brand', 'brand_id'),
        Index('idx_contacts_email', 'email'),
    )


class Campaign(Base):
    """Outreach campaigns"""
    __tablename__ = "campaigns"
    
    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    talent_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("talents.id", ondelete="CASCADE"), nullable=False)
    
    # Campaign details
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(100))
    
    # Templates
    email_template_initial: Mapped[Optional[str]] = mapped_column(Text)
    # email_template_followup_1: Mapped[Optional[str]] = mapped_column(Text)
    # email_template_followup_2: Mapped[Optional[str]] = mapped_column(Text)
    
    # Sending configuration
    send_from_email: Mapped[Optional[str]] = mapped_column(String(255))
    send_from_name: Mapped[Optional[str]] = mapped_column(String(255))
    
    # Status
    status: Mapped[str] = mapped_column(String(50), default="draft")
    approval_status: Mapped[str] = mapped_column(String(50), default="pending")
    approved_by: Mapped[Optional[str]] = mapped_column(String(255))
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Volume controls
    daily_send_limit: Mapped[int] = mapped_column(Integer, default=100)
    # total_sent: Mapped[int] = mapped_column(Integer, default=0)
    # total_delivered: Mapped[int] = mapped_column(Integer, default=0)
    # total_opened: Mapped[int] = mapped_column(Integer, default=0)
    # total_replied: Mapped[int] = mapped_column(Integer, default=0)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_metadata: Mapped[dict] = mapped_column(JSON, default=dict, name="metadata")
    
    # Relationships
    talent: Mapped["Talent"] = relationship(back_populates="campaigns")
    send_events: Mapped[list["SendEvent"]] = relationship(back_populates="campaign", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_campaigns_talent', 'talent_id'),
        Index('idx_campaigns_status', 'status'),
    )


class SendEvent(Base):
    """Individual send events (outreach activity log)"""
    __tablename__ = "send_events"
    
    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    campaign_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False)
    contact_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="CASCADE"), nullable=False)
    
    # Send details
    sequence_step: Mapped[int] = mapped_column(Integer, default=1)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Delivery tracking
    delivery_status: Mapped[str] = mapped_column(String(50), default="pending")
    delivered_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    opened_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Kit.com integration
    kit_message_id: Mapped[Optional[str]] = mapped_column(String(255))
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_metadata: Mapped[dict] = mapped_column(JSON, default=dict, name="metadata")
    
    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="send_events")
    contact: Mapped["Contact"] = relationship(back_populates="send_events")
    replies: Mapped[list["Reply"]] = relationship(back_populates="send_event", cascade="all, delete-orphan")
    
    __table_args__ = (
        UniqueConstraint('campaign_id', 'contact_id', name='uq_campaign_contact'),
        Index('idx_send_events_campaign', 'campaign_id'),
        Index('idx_send_events_contact', 'contact_id'),
    )


class Reply(Base):
    """Email replies from prospects"""
    __tablename__ = "replies"
    
    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    send_event_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("send_events.id", ondelete="CASCADE"), nullable=False)
    contact_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="CASCADE"), nullable=False)
    
    # Reply content
    subject: Mapped[Optional[str]] = mapped_column(String(500))
    body: Mapped[Optional[str]] = mapped_column(Text)
    received_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    
    # AI classification
    classification: Mapped[Optional[str]] = mapped_column(String(50))
    classification_confidence: Mapped[Optional[float]] = mapped_column(Numeric(3, 2))
    sentiment: Mapped[Optional[str]] = mapped_column(String(50))
    
    # Human handover
    needs_human_review: Mapped[bool] = mapped_column(Boolean, default=True)
    reviewed_by: Mapped[Optional[str]] = mapped_column(String(255))
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Next actions
    suggested_next_steps: Mapped[Optional[list[str]]] = mapped_column(ARRAY(Text))
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_metadata: Mapped[dict] = mapped_column(JSON, default=dict, name="metadata")
    
    # Relationships
    send_event: Mapped["SendEvent"] = relationship(back_populates="replies")
    contact: Mapped["Contact"] = relationship(back_populates="replies")
    lead: Mapped[Optional["Lead"]] = relationship(back_populates="reply", uselist=False)
    
    __table_args__ = (
        Index('idx_replies_contact', 'contact_id'),
        Index('idx_replies_classification', 'classification'),
    )


class Lead(Base):
    """Interested prospects (sales pipeline)"""
    __tablename__ = "leads"
    
    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    talent_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("talents.id", ondelete="CASCADE"), nullable=False)
    brand_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("brands.id", ondelete="CASCADE"), nullable=False)
    contact_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="CASCADE"), nullable=False)
    reply_id: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("replies.id", ondelete="SET NULL"))
    
    # Lead details
    stage: Mapped[str] = mapped_column(String(50), default="new")
    priority: Mapped[str] = mapped_column(String(50), default="medium")
    
    # Deal value
    # estimated_value: Mapped[Optional[float]] = mapped_column(Numeric(12, 2))
    # currency: Mapped[str] = mapped_column(String(3), default="USD")
    
    # # Assignment
    # assigned_to: Mapped[Optional[str]] = mapped_column(String(255))
    # assigned_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # # Notes and tracking
    notes: Mapped[Optional[str]] = mapped_column(Text)
    # next_action: Mapped[Optional[str]] = mapped_column(String(255))
    # next_action_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # # Outcomes
    # closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    # closed_reason: Mapped[Optional[str]] = mapped_column(Text)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_metadata: Mapped[dict] = mapped_column(JSON, default=dict, name="metadata")
    
    # Relationships
    talent: Mapped["Talent"] = relationship(back_populates="leads")
    brand: Mapped["Brand"] = relationship(back_populates="leads")
    contact: Mapped["Contact"] = relationship(back_populates="leads")
    reply: Mapped[Optional["Reply"]] = relationship(back_populates="lead")
    
    __table_args__ = (
        Index('idx_leads_talent', 'talent_id'),
        Index('idx_leads_stage', 'stage'),
    )


class SuppressionList(Base):
    """Global suppression list"""
    __tablename__ = "suppression_list"
    
    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    reason: Mapped[Optional[str]] = mapped_column(String(50))
    source: Mapped[Optional[str]] = mapped_column(String(100))
    added_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    extra_metadata: Mapped[dict] = mapped_column(JSON, default=dict, name="metadata")
    
    __table_args__ = (
        Index('idx_suppression_email', 'email'),
    )


# class AuditLog(Base):
#     """System audit log"""
#     __tablename__ = "audit_log"
    
#     id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
#     entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
#     entity_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
#     action: Mapped[str] = mapped_column(String(50), nullable=False)
#     actor: Mapped[Optional[str]] = mapped_column(String(255))
#     changes: Mapped[Optional[dict]] = mapped_column(JSON)
#     created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
#     __table_args__ = (
#         Index('idx_audit_entity', 'entity_type', 'entity_id'),
#     )


# Export all models
__all__ = [
    "Base",
    "Talent",
    "Brand",
    "TalentBrand",
    "Contact",
    "Campaign",
    "SendEvent",
    "Reply",
    "Lead",
    "SuppressionList",
    # "AuditLog",
]