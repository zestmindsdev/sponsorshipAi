-- Sponsorship AI Database Schema
-- PostgreSQL 15+

-- Core entity: Talents/Events
CREATE TABLE talents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL, -- athlete, musician, creator, event
    market VARCHAR(100), -- US, UK, Global, etc.
    status VARCHAR(50) DEFAULT 'active',
    
    -- Intelligence fields
    intelligence_status VARCHAR(50) DEFAULT 'pending', -- pending, processing, completed, failed
    audience_summary JSONB,
    brand_affinity_themes JSONB,
    
    -- Constraints
    excluded_categories TEXT[],
    current_sponsors TEXT[],
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Brand registry (persistent, shared across talents)
CREATE TABLE brands (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL, -- telco, finance, QSR, apparel, etc.
    website VARCHAR(500),
    market VARCHAR(100),
    
    -- Discovery metadata
    discovery_source VARCHAR(100), -- ai_generated, manual, imported
    confidence_score DECIMAL(3,2), -- 0.00 to 1.00
    
    -- Status tracking
    status VARCHAR(50) DEFAULT 'active',
    is_blacklisted BOOLEAN DEFAULT FALSE,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb,
    
    UNIQUE(name, category)
);

-- Mapping: Which brands are relevant for which talents
CREATE TABLE talent_brands (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    talent_id UUID NOT NULL REFERENCES talents(id) ON DELETE CASCADE,
    brand_id UUID NOT NULL REFERENCES brands(id) ON DELETE CASCADE,
    
    -- Relationship metadata
    relevance_score DECIMAL(3,2), -- AI-generated fit score
    rationale TEXT, -- Why this brand fits this talent
    category VARCHAR(100), -- Which category this brand was recommended under
    
    -- Status
    status VARCHAR(50) DEFAULT 'pending', -- pending, approved, contacted, rejected
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(talent_id, brand_id)
);

-- Decision-maker contacts
CREATE TABLE contacts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    brand_id UUID NOT NULL REFERENCES brands(id) ON DELETE CASCADE,
    
    -- Contact details
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(255) NOT NULL,
    title VARCHAR(255),
    department VARCHAR(100),
    phone VARCHAR(50),
    linkedin_url VARCHAR(500),
    
    -- Enrichment metadata
    enrichment_source VARCHAR(50), -- apollo, lusha, manual
    enrichment_confidence DECIMAL(3,2),
    enrichment_date TIMESTAMP,
    
    -- Email validation
    email_valid BOOLEAN DEFAULT TRUE,
    email_verification_status VARCHAR(50), -- valid, invalid, risky, unknown
    
    -- Suppression
    is_suppressed BOOLEAN DEFAULT FALSE,
    suppression_reason TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb,
    
    UNIQUE(email)
);

-- Outreach campaigns
CREATE TABLE campaigns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    talent_id UUID NOT NULL REFERENCES talents(id) ON DELETE CASCADE,
    
    -- Campaign details
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100), -- Which sponsor category this targets
    
    -- Templates
    email_template_initial TEXT,
    email_template_followup_1 TEXT,
    email_template_followup_2 TEXT,
    
    -- Sending configuration
    send_from_email VARCHAR(255),
    send_from_name VARCHAR(255),
    
    -- Status
    status VARCHAR(50) DEFAULT 'draft', -- draft, approved, sending, paused, completed
    approval_status VARCHAR(50) DEFAULT 'pending', -- pending, approved, rejected
    approved_by VARCHAR(255),
    approved_at TIMESTAMP,
    
    -- Volume controls
    daily_send_limit INTEGER DEFAULT 100,
    total_sent INTEGER DEFAULT 0,
    total_delivered INTEGER DEFAULT 0,
    total_opened INTEGER DEFAULT 0,
    total_replied INTEGER DEFAULT 0,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Individual send events (outreach activity log)
CREATE TABLE send_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    contact_id UUID NOT NULL REFERENCES contacts(id) ON DELETE CASCADE,
    
    -- Send details
    sequence_step INTEGER DEFAULT 1, -- 1=initial, 2=followup1, 3=followup2
    sent_at TIMESTAMP,
    
    -- Delivery tracking
    delivery_status VARCHAR(50) DEFAULT 'pending', -- pending, sent, delivered, bounced, failed
    delivered_at TIMESTAMP,
    opened_at TIMESTAMP,
    
    -- Kit.com integration
    kit_message_id VARCHAR(255),
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb,
    
    UNIQUE(campaign_id, contact_id)
);

-- Reply handling
CREATE TABLE replies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    send_event_id UUID NOT NULL REFERENCES send_events(id) ON DELETE CASCADE,
    contact_id UUID NOT NULL REFERENCES contacts(id) ON DELETE CASCADE,
    
    -- Reply content
    subject VARCHAR(500),
    body TEXT,
    received_at TIMESTAMP NOT NULL,
    
    -- AI classification
    classification VARCHAR(50), -- interested, not_now, not_fit, unsubscribe, other
    classification_confidence DECIMAL(3,2),
    sentiment VARCHAR(50), -- positive, neutral, negative
    
    -- Human handover
    needs_human_review BOOLEAN DEFAULT TRUE,
    reviewed_by VARCHAR(255),
    reviewed_at TIMESTAMP,
    
    -- Next actions
    suggested_next_steps TEXT[],
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Leads (interested prospects)
CREATE TABLE leads (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    talent_id UUID NOT NULL REFERENCES talents(id) ON DELETE CASCADE,
    brand_id UUID NOT NULL REFERENCES brands(id) ON DELETE CASCADE,
    contact_id UUID NOT NULL REFERENCES contacts(id) ON DELETE CASCADE,
    reply_id UUID REFERENCES replies(id) ON DELETE SET NULL,
    
    -- Lead details
    stage VARCHAR(50) DEFAULT 'new', -- new, contacted, negotiating, proposal_sent, won, lost
    priority VARCHAR(50) DEFAULT 'medium', -- low, medium, high
    
    -- Deal value
    estimated_value DECIMAL(12,2),
    currency VARCHAR(3) DEFAULT 'USD',
    
    -- Assignment
    assigned_to VARCHAR(255),
    assigned_at TIMESTAMP,
    
    -- Notes and tracking
    notes TEXT,
    next_action VARCHAR(255),
    next_action_date DATE,
    
    -- Outcomes
    closed_at TIMESTAMP,
    closed_reason TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Suppression list (global)
CREATE TABLE suppression_list (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    reason VARCHAR(50), -- unsubscribe, complaint, bounce, manual
    source VARCHAR(100), -- talent_id or 'global'
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Audit log (all system actions)
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type VARCHAR(50) NOT NULL,
    entity_id UUID NOT NULL,
    action VARCHAR(50) NOT NULL, -- created, updated, deleted, sent, etc.
    actor VARCHAR(255), -- system, user_email, make_com, etc.
    changes JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_talents_status ON talents(status);
CREATE INDEX idx_talents_intelligence_status ON talents(intelligence_status);
CREATE INDEX idx_brands_category ON brands(category);
CREATE INDEX idx_brands_status ON brands(status);
CREATE INDEX idx_talent_brands_talent ON talent_brands(talent_id);
CREATE INDEX idx_talent_brands_brand ON talent_brands(brand_id);
CREATE INDEX idx_contacts_brand ON contacts(brand_id);
CREATE INDEX idx_contacts_email ON contacts(email);
CREATE INDEX idx_campaigns_talent ON campaigns(talent_id);
CREATE INDEX idx_campaigns_status ON campaigns(status);
CREATE INDEX idx_send_events_campaign ON send_events(campaign_id);
CREATE INDEX idx_send_events_contact ON send_events(contact_id);
CREATE INDEX idx_replies_contact ON replies(contact_id);
CREATE INDEX idx_replies_classification ON replies(classification);
CREATE INDEX idx_leads_talent ON leads(talent_id);
CREATE INDEX idx_leads_stage ON leads(stage);
CREATE INDEX idx_suppression_email ON suppression_list(email);
CREATE INDEX idx_audit_entity ON audit_log(entity_type, entity_id);

-- Triggers for updated_at
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER talents_updated_at BEFORE UPDATE ON talents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER brands_updated_at BEFORE UPDATE ON brands
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER talent_brands_updated_at BEFORE UPDATE ON talent_brands
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER contacts_updated_at BEFORE UPDATE ON contacts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER campaigns_updated_at BEFORE UPDATE ON campaigns
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER send_events_updated_at BEFORE UPDATE ON send_events
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER replies_updated_at BEFORE UPDATE ON replies
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER leads_updated_at BEFORE UPDATE ON leads
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
