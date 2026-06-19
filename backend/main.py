import os
import logging
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from database import init_db, get_db, Creator, Trend, OpportunityScore, DailyBrief
from scraper import get_trends_for_niche
from brief_generator import generate_personalized_brief
from email_sender import send_daily_brief_email, build_neo_brutal_html

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("influvo.backend")

# Initialize Database tables
init_db()

app = FastAPI(title="INFLUVO API", description="AI-powered Content Opportunity Engine")

# CORS middleware for Next.js frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For hackathon simplicity. In prod, restrict to frontend domain.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic Schemas
class CreatorRegister(BaseModel):
    name: str
    email: EmailStr
    niche: str # Technology, AI, Marketing, Startups
    platform: str # YouTube, Instagram, LinkedIn, Twitter
    audience: str # Students, Professionals, Marketers, General
    country: str

class CreatorResponse(BaseModel):
    id: str
    name: str
    email: str
    niche: str
    platform: str
    audience: str
    country: str
    created_at: datetime

    class Config:
        from_attributes = True

# Pipeline Orchestration
def run_intelligence_brief_pipeline(db: Session, creator_id: str = None):
    """
    Simulates the 7:30 AM Cron Job.
    For each creator (or a single creator if creator_id is specified):
    1. Fetches trends matching the creator's niche.
    2. Groups, scores, and personalizes the Top 3.
    3. Generates AI video/post scripts.
    4. Saves the results to database.
    5. Delivers the HTML briefing via email (Resend / Fallback).
    """
    logger.info("Starting Daily Intelligence Brief Pipeline...")
    
    # Fetch creators
    if creator_id:
        creators = db.query(Creator).filter(Creator.id == creator_id).all()
    else:
        creators = db.query(Creator).all()
        
    if not creators:
        logger.warning("No registered creators found to run the pipeline for.")
        return
        
    for creator in creators:
        logger.info(f"Processing brief for {creator.name} ({creator.email})...")
        
        # Step 1: Scrape Reddit & Google Trends for creator niche
        raw_trends = get_trends_for_niche(creator.niche)
        
        # Add scraped trends to database for tracking
        db_trends = []
        for rt in raw_trends:
            trend_obj = Trend(
                title=rt["title"],
                keyword_cluster=rt["keyword_cluster"],
                source=rt["source"],
                reddit_upvotes=rt["reddit_upvotes"],
                reddit_comments=rt["reddit_comments"],
                google_search_volume=rt["google_volume"],
                google_growth=rt["google_growth"],
                category=rt["category"]
            )
            db.add(trend_obj)
            db_trends.append(trend_obj)
            
        db.commit() # Save trends to generate IDs
        
        # Step 2: Personalization and Content Generation
        # Convert DB trend models back to dict for the brief generator
        trends_dicts = []
        for t in db_trends:
            trends_dicts.append({
                "id": t.id,
                "title": t.title,
                "keyword_cluster": t.keyword_cluster,
                "source": t.source,
                "reddit_upvotes": t.reddit_upvotes,
                "reddit_comments": t.reddit_comments,
                "google_volume": t.google_search_volume,
                "google_growth": t.google_growth,
                "category": t.category
            })
            
        creator_dict = {
            "id": creator.id,
            "name": creator.name,
            "email": creator.email,
            "niche": creator.niche,
            "platform": creator.platform,
            "audience": creator.audience,
            "country": creator.country
        }
        
        brief = generate_personalized_brief(creator_dict, trends_dicts)
        brief_trends = brief["brief_trends"]
        
        if len(brief_trends) < 3:
            logger.error("Failed to compile 3 trend opportunities.")
            continue
            
        # Step 3: Save daily brief to database
        db_brief = DailyBrief(
            creator_id=creator.id,
            brief_date=datetime.utcnow().date(),
            trend_1_id=brief_trends[0]["trend_id"],
            trend_1_title=brief_trends[0]["title"],
            trend_1_score=brief_trends[0]["score"],
            trend_1_growth=brief_trends[0]["growth"],
            content_1=brief_trends[0]["content"],
            
            trend_2_id=brief_trends[1]["trend_id"],
            trend_2_title=brief_trends[1]["title"],
            trend_2_score=brief_trends[1]["score"],
            trend_2_growth=brief_trends[1]["growth"],
            content_2=brief_trends[1]["content"],
            
            trend_3_id=brief_trends[2]["trend_id"],
            trend_3_title=brief_trends[2]["title"],
            trend_3_score=brief_trends[2]["score"],
            trend_3_growth=brief_trends[2]["growth"],
            content_3=brief_trends[2]["content"]
        )
        
        db.add(db_brief)
        db.commit()
        
        # Step 4: Dispatch email briefing (HTML)
        send_daily_brief_email(creator_dict, brief_trends)
        
    logger.info("Daily Pipeline completed successfully.")


# REST API Endpoints

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

@app.post("/api/register", response_model=CreatorResponse)
def register_creator(creator_data: CreatorRegister, db: Session = Depends(get_db)):
    # Check if creator already exists
    existing = db.query(Creator).filter(Creator.email == creator_data.email).first()
    if existing:
        return existing
        
    db_creator = Creator(
        name=creator_data.name,
        email=creator_data.email,
        niche=creator_data.niche,
        platform=creator_data.platform,
        audience=creator_data.audience,
        country=creator_data.country
    )
    db.add(db_creator)
    db.commit()
    db.refresh(db_creator)
    
    # Run pipeline for this creator immediately so they get their first brief right away!
    run_intelligence_brief_pipeline(db, db_creator.id)
    
    return db_creator

@app.get("/api/creators")
def list_creators(db: Session = Depends(get_db)):
    return db.query(Creator).all()

@app.get("/api/briefs/{creator_email}")
def get_latest_brief(creator_email: str, db: Session = Depends(get_db)):
    creator = db.query(Creator).filter(Creator.email == creator_email).first()
    if not creator:
        raise HTTPException(status_code=404, detail="Creator not found")
        
    brief = db.query(DailyBrief)\
              .filter(DailyBrief.creator_id == creator.id)\
              .order_by(DailyBrief.sent_at.desc())\
              .first()
              
    if not brief:
        return {"message": "No briefs generated yet. Trigger the pipeline first."}
        
    return {
        "id": brief.id,
        "creator": {
            "name": creator.name,
            "email": creator.email,
            "niche": creator.niche,
            "platform": creator.platform,
            "audience": creator.audience,
            "country": creator.country
        },
        "brief_date": brief.brief_date,
        "trends": [
            {
                "trend_id": brief.trend_1_id,
                "title": brief.trend_1_title,
                "score": brief.trend_1_score,
                "growth": brief.trend_1_growth,
                "content": brief.content_1
            },
            {
                "trend_id": brief.trend_2_id,
                "title": brief.trend_2_title,
                "score": brief.trend_2_score,
                "growth": brief.trend_2_growth,
                "content": brief.content_2
            },
            {
                "trend_id": brief.trend_3_id,
                "title": brief.trend_3_title,
                "score": brief.trend_3_score,
                "growth": brief.trend_3_growth,
                "content": brief.content_3
            }
        ],
        "sent_at": brief.sent_at
    }

@app.get("/api/briefs/{creator_email}/html")
def get_latest_brief_html(creator_email: str, db: Session = Depends(get_db)):
    """Renders the HTML email page directly as an API response for previewing."""
    creator = db.query(Creator).filter(Creator.email == creator_email).first()
    if not creator:
        raise HTTPException(status_code=404, detail="Creator not found")
        
    brief = db.query(DailyBrief)\
              .filter(DailyBrief.creator_id == creator.id)\
              .order_by(DailyBrief.sent_at.desc())\
              .first()
              
    if not brief:
        # Fallback placeholder HTML
        return HTMLResponse("<html><body><h3>No briefs generated yet. Register or trigger pipeline!</h3></body></html>")
        
    brief_trends = [
        {
            "trend_id": brief.trend_1_id,
            "title": brief.trend_1_title,
            "score": brief.trend_1_score,
            "growth": brief.trend_1_growth,
            "content": brief.content_1,
            "scores_breakdown": {"competition_level": int(brief.trend_1_score * 0.6)}
        },
        {
            "trend_id": brief.trend_2_id,
            "title": brief.trend_2_title,
            "score": brief.trend_2_score,
            "growth": brief.trend_2_growth,
            "content": brief.content_2,
            "scores_breakdown": {"competition_level": int(brief.trend_2_score * 0.5)}
        },
        {
            "trend_id": brief.trend_3_id,
            "title": brief.trend_3_title,
            "score": brief.trend_3_score,
            "growth": brief.trend_3_growth,
            "content": brief.content_3,
            "scores_breakdown": {"competition_level": int(brief.trend_3_score * 0.4)}
        }
    ]
    
    creator_dict = {
        "name": creator.name,
        "email": creator.email,
        "niche": creator.niche,
        "platform": creator.platform,
        "audience": creator.audience,
        "country": creator.country
    }
    
    html = build_neo_brutal_html(creator_dict, brief_trends)
    return HTMLResponse(content=html)

@app.post("/api/cron/trigger")
def trigger_cron_pipeline(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Manual trigger endpoint for the Daily Brief generation pipeline."""
    # Runs the pipeline in the background so the HTTP request returns instantly
    background_tasks.add_task(run_intelligence_brief_pipeline, db)
    return {"message": "Daily brief pipeline triggered in background for all registered creators."}
