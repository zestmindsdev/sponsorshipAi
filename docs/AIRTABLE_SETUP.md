# Airtable Base Structure for Sponsorship AI

## Overview
Airtable acts as the **operator control panel** - NOT a database.
It mirrors key entities from PostgreSQL and provides trigger fields for Make.com workflows.
All tables and fields below represent the minimum surface required to validate operator workflows during the validation sprint.

---

## Table 1: Talents

### Fields:
- `talent_id` (Text) - UUID from backend
- `name` (Text) - Talent name
- `category` (Single Select) - athlete | musician
- `market` (Text) - US, UK, Global, etc.
- `status` (Single Select) - active | inactive | archived

### Trigger Fields:
- `run_ai_analysis` (Checkbox) - When checked, triggers talent intelligence
- `intelligence_status` (Single Select) - pending | processing | completed | failed
- `audience_summary` (Long Text) - JSON from backend
- `sponsor_categories` (Long Text) - JSON (read-only AI output)

### Workflow Triggers:
1. When `run_ai_analysis` is checked → Make.com calls `/api/v1/talents/{id}/analyze`
2. Backend updates `intelligence_status` and `audience_summary`

---

## Table 2: Brands

### Fields:
- `brand_id` (Text) - UUID from backend
- `name` (Text) - Brand name
- `category` (Single Select) - telco | finance | QSR | apparel | automotive | travel | tech
- `website` (URL)
- `market` (Text)
- `status` (Single Select) - active | inactive | blacklisted
- `confidence_score` (Number) - illustrative relevance score (0.0–1.0)

### Trigger Fields:
- `enrich_contacts` (Checkbox) - When checked, triggers contact enrichment
- `enrichment_status` (Single Select) - pending | processing | completed | failed
- `contacts_found` (Number) - Count of contacts discovered (informational only)

### Workflow Triggers:
1. When `enrich_contacts` is checked → Make.com calls `/api/v1/contacts/enrich`
2. Backend creates contact records and updates `enrichment_status`

---

## Setup Instructions

### 1. Create Base
1. Go to Airtable
2. Create new base: "Sponsorship AI Control Panel"
3. Create the required tables for the validation sprint

### 2. Configure Fields
- Add all fields as specified
- Set correct field types (Single Select, Checkbox, Link, etc.)
- Set default values where appropriate

### 3. Create Views
- **Talents**: "Pending Analysis" (filter: intelligence_status = pending)
- **Brands**: "Need Enrichment" (filter: enrichment_status = pending)
- **Campaigns**: "Needs Approval" (filter: approval_status = pending)
- **Leads**: "Action Required" (filter: stage = new OR stage = contacted)
- **Replies**: "Needs Review" (filter: needs_review = checked)

### 4. Grant Access
- Share base with Make.com
- Generate API key for backend sync (keys remain client-owned)

---

## Important Notes

1. **Airtable is NOT the database** - PostgreSQL is the source of truth
2. **Data flows**: Backend → Airtable (status updates), Airtable → Backend (triggers)
3. **Trigger fields** are single-use - they get unchecked after processing
4. **IDs are immutable** - Always use UUIDs from backend
5. **Stats are read-only** - Updated only by backend
6. **Airtable fields are intentionally minimal** — enrichment, scoring, and automation logic lives in the backend.

---

## Example Workflow

### Operator adds new talent:
1. Operator creates row in Talents table
2. Make.com detects new row → calls `POST /api/v1/talents`
3. Backend creates talent → returns UUID
4. Make.com updates `talent_id` field in Airtable

### Operator triggers intelligence:
1. Operator checks `run_ai_analysis` box
2. Make.com detects checkbox → calls `POST /api/v1/talents/{id}/analyze`
3. Backend runs AI → updates Airtable with illustrative results
4. Make.com unchecks `run_ai_analysis` box

### Operator approves campaign:
1. Operator reviews templates in Campaign table
2. Operator checks `approve_send` box
3. Make.com calls `POST /api/v1/campaigns/{id}/approve`
4. Backend starts sending emails via Kit.com
5. Backend updates campaign stats in Airtable

---

## Best Practices

1. **Never edit UUIDs** - They're system-generated
2. **Use checkboxes for triggers** - Not status fields
3. **Review before approval** - Especially email templates
4. **Monitor stats regularly** - Total sent, delivered, replied
5. **Keep notes updated** - In leads and campaigns
6. **During validation, outputs are reviewed for structure and flow** — not commercial accuracy.
