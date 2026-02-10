# Contact Enrichment - Success & Failure Handling

## Success Case (Apollo)

**Request:**
```json
{
  "brand_id": "abc-123",
  "roles": ["CMO", "Head of Partnerships"],
  "limit": 5
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "brand_id": "abc-123",
  "contacts_found": 5,
  "contacts": [
    {
      "first_name": "Sarah",
      "last_name": "Johnson",
      "email": "s.johnson@nike.com",
      "title": "Chief Marketing Officer",
      "confidence": 0.92,
      "phone": "+1-555-0123",
      "linkedin_url": "https://linkedin.com/in/sarahjohnson"
    },
    // ... 4 more contacts
  ],
  "enrichment_source": "apollo",
  "credits_used": 5
}
```

## Failure Case 1: Rate Limit (Apollo)

**Response (429):**
```json
{
  "success": false,
  "error": "Apollo API rate limit exceeded",
  "retry_after": 3600,
  "fallback_attempted": true,
  "fallback_source": "lusha"
}
```

**System automatically tries Lusha →**

## Failure Case 2: No Contacts Found

**Response (200 OK):**
```json
{
  "success": true,
  "brand_id": "abc-123",
  "contacts_found": 0,
  "contacts": [],
  "enrichment_source": "apollo",
  "message": "No contacts found matching criteria",
  "credits_used": 1
}
```

## Failure Case 3: Both APIs Down

**Response (200 OK):**
```json
{
  "success": true,
  "brand_id": "abc-123",
  "contacts_found": 5,
  "contacts": [...], // Mock data
  "enrichment_source": "mock",
  "credits_used": 0,
  "note": "Using mock data - API providers unavailable"
}
```

## Error Handling Flow
```
1. Try Apollo
   ↓
   Success? → Return Apollo data ✅
   ↓
   Failed? → Log error, try Lusha
   ↓
2. Try Lusha
   ↓
   Success? → Return Lusha data ✅
   ↓
   Failed? → Log error, use mock
   ↓
3. Return Mock Data ✅
   (Operator always gets results)
```