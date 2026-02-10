"""
FastAPI Main Application
Production-ready with proper middleware, error handling, and documentation
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Header, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.core.config import settings
from app.core.database import get_db, init_db, close_db
from app.models import Talent, Brand, Contact, Campaign, Reply, Lead
from app.schemas import (
    TalentCreate, Talent as TalentSchema,
    BrandCreate, Brand as BrandSchema,
    ContactEnrichmentRequest, ContactEnrichmentResult,
    OutreachGenerationRequest, OutreachGenerationResult,
    CampaignCreate, CampaignApproval, Campaign as CampaignSchema,
    LeadCreate, Lead as LeadSchema,
    SuccessResponse, ErrorResponse
)
from app.services.ai_service import ai_service
from app.services.enrichment_service import enrichment_service
from sqlalchemy import select


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler"""
    # Startup
    if settings.DEBUG:
        await init_db()
    yield
    # Shutdown
    await close_db()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ========== SECURITY ==========

async def verify_api_key(x_api_key: str = Header(...)):
    """Verify API key for Make.com webhooks"""
    if x_api_key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    return x_api_key


# # ========== HEALTH CHECK ==========

# @app.get("/health", tags=["System"])
# async def health_check():
#     """Health check endpoint"""
#     return {
#         "status": "healthy",
#         "version": settings.APP_VERSION,
#         "environment": settings.ENVIRONMENT
#     }


# ========== TALENT ENDPOINTS ==========

@app.post("/api/v1/talents", response_model=TalentSchema, tags=["Talents"])
async def create_talent(
    talent_data: TalentCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new talent"""
    talent = Talent(**talent_data.model_dump())
    db.add(talent)
    await db.commit()
    await db.refresh(talent)
    return talent


@app.get("/api/v1/talents/{talent_id}", response_model=TalentSchema, tags=["Talents"])
async def get_talent(
    talent_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get talent by ID"""
    result = await db.execute(select(Talent).where(Talent.id == talent_id))
    talent = result.scalar_one_or_none()
    
    if not talent:
        raise HTTPException(status_code=404, detail="Talent not found")
    
    return talent


@app.post("/api/v1/talents/{talent_id}/analyze", tags=["Talents", "AI"])
async def analyze_talent(
    talent_id: UUID,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """
    Run AI analysis on a talent:
    - Audience audit
    - Brand affinity themes
    - Sponsor category recommendations
    """
    # Get talent
    result = await db.execute(select(Talent).where(Talent.id == talent_id))
    talent = result.scalar_one_or_none()
    
    if not talent:
        raise HTTPException(status_code=404, detail="Talent not found")
    
    # Update status
    talent.intelligence_status = "processing"
    await db.commit()
    
    try:
        # Run AI analysis
        intelligence = await ai_service.analyze_talent(
            talent_name=talent.name,
            talent_category=talent.category,
            market=talent.market,
            excluded_categories=talent.excluded_categories
        )
        
        # Update talent with results
        talent.audience_summary = intelligence.audience_summary
        talent.brand_affinity_themes = intelligence.brand_affinity_themes
        talent.intelligence_status = "completed"
        talent.extra_metadata = {
            **talent.extra_metadata,
            "sponsor_categories": intelligence.sponsor_categories
        }
        
        await db.commit()
        await db.refresh(talent)
        
        return SuccessResponse(
            message="Talent analysis completed",
            data={
                "talent_id": str(talent.id),
                "intelligence": intelligence.model_dump(),
            }
        )
    
    except Exception as e:
        talent.intelligence_status = "failed"
        await db.commit()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


# # ========== BRAND ENDPOINTS ==========

# @app.post("/api/v1/brands/discover", tags=["Brands", "AI"])
# async def discover_brands(
#     talent_id: UUID,
#     category: str,
#     limit: int = 10,
#     db: AsyncSession = Depends(get_db),
#     api_key: str = Depends(verify_api_key)
# ):
#     """
#     Discover brands for a talent in a specific category
#     Creates brand records and talent-brand mappings
#     """
#     # Get talent
#     result = await db.execute(select(Talent).where(Talent.id == talent_id))
#     talent = result.scalar_one_or_none()
    
#     if not talent:
#         raise HTTPException(status_code=404, detail="Talent not found")
    
#     # Run brand discovery
#     discovery = await ai_service.discover_brands(
#         talent_name=talent.name,
#         category=category,
#         market=talent.market,
#         limit=limit
#     )
    
#     created_brands = []
    
#     for brand_data in discovery.brands:
#         # Check if brand exists
#         result = await db.execute(
#             select(Brand).where(
#                 Brand.name == brand_data["name"],
#                 Brand.category == category
#             )
#         )
#         brand = result.scalar_one_or_none()
        
#         if not brand:
#             # Create new brand
#             brand = Brand(
#                 name=brand_data["name"],
#                 category=category,
#                 website=brand_data.get("website"),
#                 market=brand_data.get("market"),
#                 discovery_source="ai_generated",
#                 confidence_score=brand_data.get("confidence", 0.8)
#             )
#             db.add(brand)
#             await db.flush()  # Get brand ID
        
#         # Create talent-brand mapping (if not exists)
#         from app.models import TalentBrand
#         result = await db.execute(
#             select(TalentBrand).where(
#                 TalentBrand.talent_id == talent_id,
#                 TalentBrand.brand_id == brand.id
#             )
#         )
#         talent_brand = result.scalar_one_or_none()
        
#         if not talent_brand:
#             talent_brand = TalentBrand(
#                 talent_id=talent_id,
#                 brand_id=brand.id,
#                 category=category,
#                 relevance_score=brand_data.get("confidence", 0.8),
#                 rationale=brand_data.get("fit_rationale")
#             )
#             db.add(talent_brand)
        
#         created_brands.append({
#             "brand_id": str(brand.id),
#             "name": brand.name,
#             "category": brand.category,
#             "confidence": brand.confidence_score
#         })
    
#     await db.commit()
    
#     return SuccessResponse(
#         message=f"Discovered {len(created_brands)} brands in {category}",
#         data={
#             "talent_id": str(talent_id),
#             "category": category,
#             "brands": created_brands,
#             "rationale": discovery.rationale
#         }
#     )


# # ========== CONTACT ENRICHMENT ==========

# @app.post("/api/v1/contacts/enrich", response_model=ContactEnrichmentResult, tags=["Contacts"])
# async def enrich_contacts(
#     request: ContactEnrichmentRequest,
#     db: AsyncSession = Depends(get_db),
#     api_key: str = Depends(verify_api_key)
# ):
#     """
#     Find and enrich decision-maker contacts for a brand
#     Uses Apollo/Lusha to find emails and contact info
#     """
#     # Get brand
#     result = await db.execute(select(Brand).where(Brand.id == request.brand_id))
#     brand = result.scalar_one_or_none()
    
#     if not brand:
#         raise HTTPException(status_code=404, detail="Brand not found")
    
#     if not brand.website:
#         raise HTTPException(status_code=400, detail="Brand has no website configured")
    
#     # Enrich contacts
#     enrichment_result = await enrichment_service.enrich_brand_contacts(
#         brand_id=str(brand.id),
#         brand_name=brand.name,
#         brand_website=brand.website,
#         roles=request.roles,
#         limit=request.limit
#     )
    
#     # Save contacts to database
#     from datetime import datetime
#     for contact_data in enrichment_result.contacts:
#         # Check if contact exists
#         result = await db.execute(
#             select(Contact).where(Contact.email == contact_data["email"])
#         )
#         existing_contact = result.scalar_one_or_none()
        
#         if not existing_contact:
#             contact = Contact(
#                 brand_id=brand.id,
#                 first_name=contact_data.get("first_name"),
#                 last_name=contact_data.get("last_name"),
#                 email=contact_data["email"],
#                 title=contact_data.get("title"),
#                 phone=contact_data.get("phone"),
#                 linkedin_url=contact_data.get("linkedin_url"),
#                 enrichment_source=enrichment_result.enrichment_source,
#                 enrichment_confidence=contact_data.get("confidence"),
#                 enrichment_date=datetime.utcnow()
#             )
#             db.add(contact)
    
#     await db.commit()
    
#     return enrichment_result


# # ========== CAMPAIGN & OUTREACH ==========

# @app.post("/api/v1/campaigns/generate-outreach", response_model=OutreachGenerationResult, tags=["Campaigns", "AI"])
# async def generate_outreach(
#     request: OutreachGenerationRequest,
#     db: AsyncSession = Depends(get_db),
#     api_key: str = Depends(verify_api_key)
# ):
#     """
#     Generate AI-powered outreach email templates
#     """
#     # Get talent
#     result = await db.execute(select(Talent).where(Talent.id == request.talent_id))
#     talent = result.scalar_one_or_none()
    
#     if not talent:
#         raise HTTPException(status_code=404, detail="Talent not found")
    
#     # Generate outreach
#     outreach = await ai_service.generate_outreach(
#         talent_name=talent.name,
#         talent_category=talent.category,
#         sponsor_category=request.category,
#         brand_examples=request.brand_examples,
#         tone=request.tone
#     )
    
#     return outreach


# @app.post("/api/v1/campaigns", response_model=CampaignSchema, tags=["Campaigns"])
# async def create_campaign(
#     campaign_data: CampaignCreate,
#     db: AsyncSession = Depends(get_db)
# ):
#     """Create a new outreach campaign"""
#     campaign = Campaign(**campaign_data.model_dump())
#     db.add(campaign)
#     await db.commit()
#     await db.refresh(campaign)
#     return campaign


# @app.post("/api/v1/campaigns/{campaign_id}/approve", tags=["Campaigns"])
# async def approve_campaign(
#     campaign_id: UUID,
#     approval: CampaignApproval,
#     db: AsyncSession = Depends(get_db),
#     api_key: str = Depends(verify_api_key)
# ):
#     """Approve or reject a campaign for sending"""
#     result = await db.execute(select(Campaign).where(Campaign.id == campaign_id))
#     campaign = result.scalar_one_or_none()
    
#     if not campaign:
#         raise HTTPException(status_code=404, detail="Campaign not found")
    
#     from datetime import datetime
#     if approval.approved:
#         campaign.approval_status = "approved"
#         campaign.status = "approved"
#         campaign.approved_by = approval.approved_by
#         campaign.approved_at = datetime.utcnow()
#     else:
#         campaign.approval_status = "rejected"
#         campaign.status = "draft"
    
#     await db.commit()
    
#     return SuccessResponse(
#         message=f"Campaign {'approved' if approval.approved else 'rejected'}",
#         data={"campaign_id": str(campaign_id)}
#     )


# ========== LEADS ==========

# @app.post("/api/v1/leads", response_model=LeadSchema, tags=["Leads"])
# async def create_lead(
#     lead_data: LeadCreate,
#     db: AsyncSession = Depends(get_db)
# ):
#     """Create a new lead from an interested reply"""
#     lead = Lead(**lead_data.model_dump())
#     db.add(lead)
#     await db.commit()
#     await db.refresh(lead)
#     return lead


# @app.get("/api/v1/leads", tags=["Leads"])
# async def list_leads(
#     stage: str = None,
#     talent_id: UUID = None,
#     db: AsyncSession = Depends(get_db)
# ):
#     """List leads with optional filters"""
#     query = select(Lead)
    
#     if stage:
#         query = query.where(Lead.stage == stage)
#     if talent_id:
#         query = query.where(Lead.talent_id == talent_id)
    
#     result = await db.execute(query.limit(100))
#     leads = result.scalars().all()
    
#     return {"leads": [LeadSchema.model_validate(lead) for lead in leads]}


# ========== WEBHOOKS ==========

# @app.post("/api/v1/webhooks/kit/reply", tags=["Webhooks"])
# async def kit_reply_webhook(
#     event_data: dict,
#     db: AsyncSession = Depends(get_db)
# ):
#     """
#     Handle email reply webhooks from Kit.com
#     Classifies reply and creates lead if interested
#     """
#     # This is a simplified implementation
#     # Real Kit.com webhook structure may vary
    
#     email = event_data.get("subscriber_email")
#     subject = event_data.get("subject", "")
#     body = event_data.get("body", "")
    
#     # Find the send event
#     from app.models import SendEvent
#     result = await db.execute(
#         select(SendEvent).join(Contact).where(Contact.email == email)
#     )
#     send_event = result.scalar_one_or_none()
    
#     if not send_event:
#         return {"status": "ignored", "reason": "send event not found"}
    
#     # Classify the reply
#     classification = await ai_service.classify_reply(
#         email_subject=subject,
#         email_body=body
#     )
    
#     # Create reply record
#     from datetime import datetime
#     reply = Reply(
#         send_event_id=send_event.id,
#         contact_id=send_event.contact_id,
#         subject=subject,
#         body=body,
#         received_at=datetime.utcnow(),
#         classification=classification.classification,
#         classification_confidence=classification.confidence,
#         sentiment=classification.sentiment,
#         needs_human_review=classification.needs_human_review,
#         suggested_next_steps=classification.suggested_next_steps
#     )
#     db.add(reply)
#     await db.flush()
    
#     # If interested, create lead
#     if classification.classification == "interested":
#         # Get campaign to find talent
#         campaign = send_event.campaign
        
#         lead = Lead(
#             talent_id=campaign.talent_id,
#             brand_id=send_event.contact.brand_id,
#             contact_id=send_event.contact_id,
#             reply_id=reply.id,
#             stage="new",
#             priority="high" if classification.confidence > 0.8 else "medium"
#         )
#         db.add(lead)
    
#     await db.commit()
    
#     return {
#         "status": "processed",
#         "classification": classification.classification,
#         "lead_created": classification.classification == "interested"
#     }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)