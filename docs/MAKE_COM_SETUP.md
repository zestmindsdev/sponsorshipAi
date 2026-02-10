# Make.com Workflows for Sponsorship AI

## Overview
Make.com acts as the **event glue** between Airtable and the FastAPI backend.
It triggers workflows when Airtable fields change and updates Airtable with results.

---

## Workflow 1: Talent Intelligence Trigger

### Trigger:
- **Module**: Airtable "Watch Records"
- **Table**: Talents
- **Trigger Field**: `run_ai_analysis` = checked

### Actions:
1. **HTTP Request** - Call Backend API
   - URL: `https://your-api.com/api/v1/talents/{talent_id}/analyze`
   - Method: POST
   - Headers:
     ```json
     {
       "X-API-Key": "your-api-key",
       "Content-Type": "application/json"
     }
     ```

2. **Airtable Update** - Update Talent Record
   - Record ID: `{talent_id from trigger}`
   - Fields:
     ```json
     {
       "intelligence_status": "{{response.data.intelligence.status}}",
       "audience_summary": "{{response.data.intelligence.audience_summary}}",
       "sponsor_categories": "{{response.data.intelligence.sponsor_categories}}",
       "run_ai_analysis": false
     }
     ```

### Error Handling:
- Add "Error Handler" module
- On error: Update Airtable with `intelligence_status` = "failed"
- Log error to monitoring system

---

## Workflow 2: Brand Discovery Trigger

### Trigger:
- **Module**: Airtable "Watch Records"
- **Table**: Talents
- **Trigger Field**: `discover_brands_for_category` is not empty

### Actions:
1. **HTTP Request** - Discover Brands
   - URL: `https://your-api.com/api/v1/brands/discover`
   - Method: POST
   - Body:
     ```json
     {
       "talent_id": "{{talent_id}}",
       "category": "{{discover_brands_for_category}}",
       "limit": 10
     }
     ```

2. **Iterator** - Loop Through Discovered Brands
   - Array: `{{response.data.brands}}`

3. **Airtable Create/Update** - Add Brand Records
   - For each brand in iterator:
   ```json
   {
     "brand_id": "{{brand.brand_id}}",
     "name": "{{brand.name}}",
     "category": "{{brand.category}}",
     "confidence_score": "{{brand.confidence}}"
   }
   ```

4. **Airtable Update** - Clear Trigger Field
   - Update Talents record
   - Set `discover_brands_for_category` = empty

---

## Workflow 3: Contact Enrichment Trigger

### Trigger:
- **Module**: Airtable "Watch Records"
- **Table**: Brands
- **Trigger Field**: `enrich_contacts` = checked

### Actions:
1. **HTTP Request** - Enrich Contacts
   - URL: `https://your-api.com/api/v1/contacts/enrich`
   - Method: POST
   - Body:
     ```json
     {
       "brand_id": "{{brand_id}}",
       "roles": ["CMO", "Head of Partnerships", "Head of Sponsorship"],
       "limit": 5
     }
     ```

2. **Airtable Update** - Update Brand Status
   - Fields:
     ```json
     {
       "enrichment_status": "completed",
       "contacts_found": "{{response.contacts_found}}",
       "enrich_contacts": false
     }
     ```

### Rate Limiting:
- Add "Sleep" module: 1 second between requests
- Prevents hitting Apollo/Lusha rate limits

---

## Workflow 4: Campaign Approval

### Trigger:
- **Module**: Airtable "Watch Records"
- **Table**: Campaigns
- **Trigger Field**: `approve_send` = checked

### Actions:
1. **HTTP Request** - Approve Campaign
   - URL: `https://your-api.com/api/v1/campaigns/{campaign_id}/approve`
   - Method: POST
   - Body:
     ```json
     {
       "approved": true,
       "approved_by": "{{current_user_email}}"
     }
     ```

2. **Airtable Update** - Update Campaign
   - Fields:
     ```json
     {
       "approval_status": "approved",
       "status": "approved",
       "approve_send": false
     }
     ```

---

## Workflow 5: Kit.com Reply Webhook Handler

### Trigger:
- **Module**: Webhooks "Custom Webhook"
- **Webhook URL**: `https://hook.make.com/xyz123abc`
- Configure in Kit.com: Settings → Webhooks → Add webhook

### Actions:
1. **HTTP Request** - Process Reply
   - URL: `https://your-api.com/api/v1/webhooks/kit/reply`
   - Method: POST
   - Body: Forward entire webhook payload

2. **Router** - Branch Based on Classification
   - Route 1: If `classification` = "interested"
     - Create record in Leads table
     - Send Slack notification to sales team
   
   - Route 2: If `classification` = "unsubscribe"
     - Update contact suppression status
   
   - Route 3: Otherwise
     - Log to monitoring

---

## Workflow 6: Campaign Stats Sync

### Trigger:
- **Module**: Airtable "Watch Records"
- **Table**: Campaigns
- **Trigger Field**: `status` = "sending"
- **Schedule**: Every 15 minutes

### Actions:
1. **HTTP Request** - Get Campaign Stats
   - URL: `https://your-api.com/api/v1/campaigns/{campaign_id}/stats`
   - Method: GET

2. **Airtable Update** - Sync Stats
   - Fields:
     ```json
     {
       "total_sent": "{{response.total_sent}}",
       "total_delivered": "{{response.total_delivered}}",
       "total_opened": "{{response.total_opened}}",
       "total_replied": "{{response.total_replied}}"
     }
     ```

---

## Setup Instructions

### 1. Create Make.com Account
- Sign up at https://make.com
- Choose appropriate plan (Pro recommended for this volume)

### 2. Connect Airtable
- Add Airtable connection
- Authorize with your Airtable account
- Select "Sponsorship AI Control Panel" base

### 3. Create Scenarios
- Create each workflow as a separate scenario
- Name clearly: "Talent Intelligence Trigger", etc.
- Test with sample data before activating

### 4. Configure Webhooks
- Create custom webhooks for Kit.com replies
- Add webhook URL to Kit.com settings
- Test with sample reply

### 5. Set API Keys
- Store backend API key in Make.com credentials
- Use {{connection.api_key}} in HTTP headers
- Never hardcode sensitive data

### 6. Enable Error Handling
- Add error handlers to ALL workflows
- Log errors to Airtable or Slack
- Set up failure notifications

### 7. Monitor Usage
- Make.com has operation limits
- Monitor: Data Transfer, Operations, Active Scenarios
- Upgrade plan if needed

---

## Best Practices

### 1. Single Responsibility
- Each scenario does ONE thing
- Don't create mega-workflows
- Easier to debug and maintain

### 2. Idempotency
- Workflows should be safe to run multiple times
- Check for existing records before creating
- Use unique IDs (UUIDs)

### 3. Error Recovery
- Always add error handlers
- Log failures to Airtable
- Send alerts on critical errors

### 4. Rate Limiting
- Add delays between API calls
- Respect Apollo/Lusha limits
- Use batch operations where possible

### 5. Testing
- Test each workflow thoroughly
- Use test data first
- Monitor logs during initial rollout

### 6. Documentation
- Document each scenario
- Include example payloads
- Note any special handling

---

## Troubleshooting

### Workflow Not Triggering
- Check Airtable connection
- Verify trigger field is set correctly
- Review Make.com execution history

### API Calls Failing
- Check API key in headers
- Verify endpoint URL
- Review backend logs

### Rate Limits Hit
- Add delays between requests
- Reduce batch sizes
- Upgrade enrichment provider plan

### Data Not Syncing
- Check field mappings
- Verify data types match
- Review Airtable permissions

---

## Example Scenario JSON

```json
{
  "name": "Talent Intelligence Trigger",
  "flow": [
    {
      "id": 1,
      "module": "airtable:watchRecords",
      "mapper": {
        "base": "{{airtable.base_id}}",
        "table": "Talents",
        "triggerField": "run_ai_analysis",
        "view": "All"
      }
    },
    {
      "id": 2,
      "module": "http:ActionSendData",
      "mapper": {
        "url": "https://api.example.com/api/v1/talents/{{1.talent_id}}/analyze",
        "method": "POST",
        "headers": [
          {
            "name": "X-API-Key",
            "value": "{{connection.api_key}}"
          }
        ]
      }
    },
    {
      "id": 3,
      "module": "airtable:updateARecord",
      "mapper": {
        "record": "{{1.id}}",
        "fields": {
          "intelligence_status": "{{2.data.intelligence.status}}",
          "run_ai_analysis": false
        }
      }
    }
  ]
}
```

---

## Monitoring Dashboard

Create an Airtable view for monitoring:

**View: "System Status"**
- Show: All active workflows
- Columns: Name, Last Run, Status, Errors
- Filter: Errors > 0
- Sort: Last Run (descending)

This gives operators visibility into system health.
