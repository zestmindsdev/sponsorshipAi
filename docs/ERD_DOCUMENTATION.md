# Entity Relationship Diagram (ERD)

## Visual Representation

```
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│     TALENTS     │         │ TALENT_BRANDS   │         │     BRANDS      │
├─────────────────┤         ├─────────────────┤         ├─────────────────┤
│ • id (PK)       │────────<│ • id (PK)       │>────────│ • id (PK)       │
│ • name          │         │ • talent_id (FK)│         │ • name          │
│ • category      │         │ • brand_id (FK) │         │ • category      │
│ • market        │         │ • relevance     │         │ • website       │
│ • status        │         │ • rationale     │         │ • market        │
│ • intelligence  │         │ • category      │         │ • confidence    │
│ • audience      │         │ • status        │         │ • status        │
│ • affinity      │         └─────────────────┘         │ • blacklisted   │
└─────────────────┘                                     └─────────────────┘
        │                                                       │
        │                                                       │
        │                                                       ▼
        │                                               ┌─────────────────┐
        │                                               │    CONTACTS     │
        │                                               ├─────────────────┤
        │                                               │ • id (PK)       │
        │                                               │ • brand_id (FK) │
        │                                               │ • first_name    │
        │                                               │ • last_name     │
        │                                               │ • email (UNIQUE)│
        │                                               │ • title         │
        │                                               │ • phone         │
        │                                               │ • linkedin      │
        │                                               │ • enrichment    │
        │                                               │ • suppressed    │
        │                                               └─────────────────┘
        │                                                       │
        │                                                       │
        ▼                                                       │
┌─────────────────┐                                           │
│   CAMPAIGNS     │                                           │
├─────────────────┤                                           │
│ • id (PK)       │                                           │
│ • talent_id (FK)│                                           │
│ • name          │                                           │
│ • category      │                                           │
│ • templates     │                                           │
│ • status        │                                           │
│ • approval      │                                           │
│ • stats         │                                           │
└─────────────────┘                                           │
        │                                                       │
        │                                                       │
        ▼                                                       │
┌─────────────────┐                                           │
│  SEND_EVENTS    │                                           │
├─────────────────┤                                           │
│ • id (PK)       │<──────────────────────────────────────────┘
│ • campaign (FK) │
│ • contact (FK)  │
│ • sequence_step │
│ • sent_at       │
│ • delivered     │
│ • opened        │
│ • kit_msg_id    │
└─────────────────┘
        │
        │
        ▼
┌─────────────────┐         ┌─────────────────┐
│     REPLIES     │         │      LEADS      │
├─────────────────┤         ├─────────────────┤
│ • id (PK)       │────────>│ • id (PK)       │
│ • send_evt (FK) │         │ • talent_id (FK)│
│ • contact (FK)  │         │ • brand_id (FK) │
│ • subject       │         │ • contact (FK)  │
│ • body          │         │ • reply_id (FK) │
│ • received_at   │         │ • stage         │
│ • classification│         │ • priority      │
│ • sentiment     │         │ • value         │
│ • needs_review  │         │ • assigned_to   │
│ • next_steps    │         │ • notes         │
└─────────────────┘         └─────────────────┘

```

---

## Relationships

### Core Entities:

1. **Talents** (1) ←→ (N) **TalentBrands** ←→ (N) **Brands** (Many-to-Many)
   - One talent can target many brands
   - One brand can be targeted by many talents
   - TalentBrands is the junction table with relevance metadata

2. **Brands** (1) ←→ (N) **Contacts** (One-to-Many)
   - Each brand has multiple decision-maker contacts
   - Contacts are unique by email (global constraint)

3. **Talents** (1) ←→ (N) **Campaigns** (One-to-Many)
   - Each talent can have multiple campaigns (different categories)
   - Each campaign belongs to one talent

4. **Campaigns** (1) ←→ (N) **SendEvents** ←→ (N) **Contacts** (Many-to-Many)
   - One campaign sends to many contacts
   - One contact can receive emails from many campaigns
   - SendEvents is the junction table with delivery tracking

5. **SendEvents** (1) ←→ (N) **Replies** (One-to-Many)
   - Each send event can have multiple replies (rare, but possible)
   - Each reply belongs to one send event

6. **Replies** (1) ←→ (1) **Leads** (One-to-One, Optional)
   - Interested replies become leads
   - Not all replies become leads (only "interested" ones)

---

## Key Constraints

### Uniqueness:
- `brands.name + brands.category` → Prevents duplicate brands
- `contacts.email` → Global email uniqueness
- `talent_brands.talent_id + talent_brands.brand_id` → No duplicate mappings
- `send_events.campaign_id + send_events.contact_id` → One email per contact per campaign
- `suppression_list.email` → Global suppression

### Foreign Keys with CASCADE:
- Deleting a Talent → Cascades to TalentBrands, Campaigns, Leads
- Deleting a Brand → Cascades to TalentBrands, Contacts, Leads
- Deleting a Campaign → Cascades to SendEvents
- Deleting a Contact → Cascades to SendEvents, Replies, Leads

### Indexes for Performance:
- All foreign keys are indexed
- Status fields are indexed (for filtering)
- Email fields are indexed (for lookups)
- Classification fields are indexed (for reporting)

---

## Data Flow

### 1. Talent Creation:
```
Operator → Airtable → Make.com → POST /talents → PostgreSQL
```

### 2. Intelligence Analysis:
```
Operator triggers → Make.com → POST /talents/{id}/analyze
↓
AI Service analyzes talent
↓
Updates: audience_summary, brand_affinity_themes, sponsor_categories
↓
PostgreSQL → Make.com → Airtable (display results)
```

### 3. Brand Discovery:
```
Operator selects category → Make.com → POST /brands/discover
↓
AI Service generates brand list
↓
Creates: Brands + TalentBrands records
↓
PostgreSQL → Make.com → Airtable (display brands)
```

### 4. Contact Enrichment:
```
Operator triggers → Make.com → POST /contacts/enrich
↓
Apollo/Lusha finds decision-makers
↓
Creates: Contact records
↓
PostgreSQL → Make.com → Airtable (display contacts)
```

### 5. Campaign Execution:
```
Operator approves → Make.com → POST /campaigns/{id}/approve
↓
Kit.com sends emails
↓
Creates: SendEvent records for each contact
↓
PostgreSQL → Make.com → Airtable (update stats)
```

### 6. Reply Processing:
```
Kit.com webhook → Make.com → POST /webhooks/kit/reply
↓
AI Service classifies reply
↓
Creates: Reply record
↓
If interested → Creates: Lead record
↓
PostgreSQL → Make.com → Airtable (notify operator)
```

---

## Scale Considerations

### Current Design Supports:
- **Talents**: 1,000+ (lightweight records)
- **Brands**: 100,000+ (persistent registry)
- **Contacts**: 500,000+ (indexed by email)
- **Campaigns**: 10,000+ (one per talent per category)
- **SendEvents**: 10,000,000+ (partitioned by campaign_id)
- **Replies**: 1,000,000+ (partitioned by received_at)

### Performance Optimization:
1. **Indexes**: All foreign keys + common filters
2. **Partitioning**: SendEvents by date (future)
3. **Archiving**: Move old campaigns to archive table (future)
4. **Caching**: Redis for frequently accessed data (future)

---

## Why This Schema?

### ✅ Pros:
1. **Normalized**: No data duplication
2. **Scalable**: Handles millions of records
3. **Audit Trail**: Full history in audit_log
4. **Flexible**: Easy to add new fields/tables
5. **Performance**: Proper indexes on hot paths

### 🎯 Design Decisions:

**Why separate Brands table?**
- Same brand may fit multiple talents
- Prevents duplicate Apollo/Lusha calls
- Enables learning: "Nike works well for athletes"

**Why TalentBrands junction table?**
- Tracks WHY a brand was recommended for a talent
- Stores AI-generated relevance score
- Allows approval workflow per brand

**Why unique email constraint on Contacts?**
- Prevents duplicate outreach
- Simplifies suppression checking
- Enables global contact registry

**Why SendEvents instead of just Campaigns?**
- Need per-contact delivery tracking
- Enables precise analytics
- Required for reply threading

**Why separate Leads table?**
- Not all replies become leads
- Leads have different lifecycle than replies
- Enables sales pipeline management

---

This ERD is production-ready and optimized for the sponsorship workflow.
