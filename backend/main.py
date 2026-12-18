import os
import time
import logging
import threading
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from database import init_db, get_db, Creator, Trend, OpportunityScore, DailyBrief
from scraper import get_trends_for_niche
from brief_generator import generate_personalized_brief
from email_sender import send_daily_brief_email, build_neo_brutal_html
from html_exporter import export_all_niche_html, write_niche_index_html

# Real-Time Polling Progress Tracking & Concurrency Locks
scan_statuses = {}  # creator_email -> {"status": str, "progress": int}
_locks_guard = threading.Lock()
_creator_locks = {}

def _get_creator_lock(creator_id: str) -> threading.Lock:
    with _locks_guard:
        if creator_id not in _creator_locks:
            _creator_locks[creator_id] = threading.Lock()
        return _creator_locks[creator_id]

def run_pipeline_in_background(creator_id: str = None):
    """Runs the intelligence pipeline in a dedicated DB session for BackgroundTasks."""
    db = SessionLocal()
    try:
        run_intelligence_brief_pipeline(db, creator_id)
    except Exception as e:
        logger.error(f"Background pipeline error: {e}")
    finally:
        db.close()

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("influvo.backend")

# Initialize Database tables
init_db()

app = FastAPI(title="INFLUVO API", description="AI-powered Content Opportunity Engine")

import asyncio
from database import SessionLocal

ALL_NICHES = [
    "Technology", "AI", "Marketing", "Startups", "Finance",
    "Fitness", "Education", "Entertainment", "Lifestyle", "Politics", "Sports"
]
_daily_news_cache: dict[str, dict] = {}
_daily_news_cache_lock = threading.Lock()
DAILY_NEWS_TTL_SECONDS = 900  # 15 minutes

async def periodic_news_fetch_loop():
    logger.info("Initializing background real-time data polling pipeline (interval loop)...")
    await asyncio.sleep(3)
    while True:
        try:
            logger.info("Background verification pipeline: Starting live data polling...")
            from concurrent.futures import ThreadPoolExecutor

            def _scrape_topic(n: str):
                return n, get_trends_for_niche(n, use_google_trends=False)

            by_niche = {}
            with ThreadPoolExecutor(max_workers=4) as pool:
                for n, raw_trends in pool.map(_scrape_topic, ALL_NICHES):
                    by_niche[n] = raw_trends

            db = SessionLocal()
            try:
                new_trends_added = 0
                for n, raw_trends in by_niche.items():
                    for rt in raw_trends:
                        exists = db.query(Trend).filter(Trend.title == rt["title"]).first()
                        if not exists:
                            trend_obj = Trend(
                                title=rt["title"],
                                keyword_cluster=rt["keyword_cluster"],
                                source=rt["source"],
                                reddit_upvotes=rt["reddit_upvotes"],
                                reddit_comments=rt["reddit_comments"],
                                google_search_volume=rt["google_volume"],
                                google_growth=rt["google_growth"],
                                category=rt["category"],
                                hours_ago=rt.get("hours_ago", 12.0),
                                freshness_score=rt.get("freshness_score", 70),
                                display_time=rt.get("display_time", "Published 12 hours ago")
                            )
                            db.add(trend_obj)
                            new_trends_added += 1
                db.commit()
                export_all_niche_html(by_niche)
                logger.info(f"Background verification pipeline complete. Added {new_trends_added} new real-time articles and updated index.html files.")
            except Exception as inner_err:
                logger.error(f"Error inside periodic_news_fetch_loop database operations: {inner_err}")
            finally:
                db.close()
        except Exception as outer_err:
            logger.error(f"Error in background polling pipeline manager: {outer_err}")
        # Poll every 30 minutes
        await asyncio.sleep(1800)

@app.on_event("startup")
async def startup_event():
    if os.getenv("VERCEL"):
        logger.info("Running on Vercel serverless: skipping background polling loop.")
        return
    logger.info("FastAPI startup: Scheduling periodic background news fetch task...")
    asyncio.create_task(periodic_news_fetch_loop())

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

class ChatRequest(BaseModel):
    message: str
    currentTrendContext: str = "General"
    niche: str = "Technology"
    platform: str = "LinkedIn"
    audience: str = "Students"
    country: str = "India"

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
        lock = _get_creator_lock(creator.id)
        with lock:
            try:
                _process_creator_brief(db, creator)
            except Exception as e:
                logger.error(f"Failed processing brief for {creator.email}: {e}")
                scan_statuses[creator.email] = {"status": "error", "progress": 0}
        
    logger.info("Daily Pipeline completed successfully.")


def _process_creator_brief(db: Session, creator: Creator):
        scan_statuses[creator.email] = {"status": "scanning", "progress": 15}
        logger.info(f"Processing brief for {creator.name} ({creator.email})...")
        
        # Step 1: Scrape Web News & Google News for creator niche (fast mode)
        raw_trends = get_trends_for_niche(creator.niche, country=creator.country, use_google_trends=False)
        url_by_title = {rt["title"]: rt.get("url", "") for rt in raw_trends}
        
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
                category=rt["category"],
                hours_ago=rt.get("hours_ago", 12.0),
                freshness_score=rt.get("freshness_score", 70),
                display_time=rt.get("display_time", "Published 12 hours ago")
            )
            db.add(trend_obj)
            db_trends.append(trend_obj)
            
        db.commit() # Save trends to generate IDs
        scan_statuses[creator.email] = {"status": "analyzing", "progress": 40}
        
        # Step 2: Personalization and Content Generation
        # Convert DB trend models back to dict for the brief generator
        import random
        
        niche_map = {
            "Technology": ["Technology", "technology"],
            "AI": ["AI", "ai"],
            "Marketing": ["Marketing", "marketing"],
            "Startups": ["Startups", "startup", "startups"],
            "Finance": ["Finance", "finance"],
            "Fitness": ["Fitness", "fitness"],
            "Education": ["Education", "education"],
            "Entertainment": ["Entertainment", "entertainment"],
            "Lifestyle": ["Lifestyle", "lifestyle"],
            "Politics": ["Politics", "politics"],
            "Sports": ["Sports", "sports"]
        }
        
        user_niche = creator.niche
        allowed_categories = niche_map.get(user_niche, [user_niche.lower(), user_niche])
        
        trends_dicts = []
        for t in db_trends:
            if t.category in allowed_categories:
                trends_dicts.append({
                    "id": t.id,
                    "title": t.title,
                    "url": url_by_title.get(t.title, ""),
                    "keyword_cluster": t.keyword_cluster,
                    "source": t.source,
                    "reddit_upvotes": t.reddit_upvotes,
                    "reddit_comments": t.reddit_comments,
                    "google_volume": t.google_search_volume,
                    "google_growth": t.google_growth,
                    "category": t.category,
                    "hours_ago": t.hours_ago or 12.0,
                    "freshness_score": t.freshness_score or 70,
                    "display_time": t.display_time or "Published 12 hours ago"
                })
                
        # If no trends match the allowed categories in the database, fall back to scraping them directly
        if not trends_dicts:
            logger.warning(f"No trends matched category {user_niche} in database. Generating niche fallback.")
            raw_trends = get_trends_for_niche(user_niche)
            for rt in raw_trends:
                trends_dicts.append({
                    "id": f"fallback_{random.randint(100, 999)}",
                    "title": rt["title"],
                    "keyword_cluster": rt["keyword_cluster"],
                    "source": rt["source"],
                    "reddit_upvotes": rt["reddit_upvotes"],
                    "reddit_comments": rt["reddit_comments"],
                    "google_volume": rt["google_volume"],
                    "google_growth": rt["google_growth"],
                    "category": rt["category"],
                    "hours_ago": rt.get("hours_ago", 12.0),
                    "freshness_score": rt.get("freshness_score", 70),
                    "display_time": rt.get("display_time", "Published 12 hours ago")
                })
            
        scan_statuses[creator.email] = {"status": "scoring", "progress": 65}
        creator_dict = {
            "id": creator.id,
            "name": creator.name,
            "email": creator.email,
            "niche": creator.niche,
            "platform": creator.platform,
            "audience": creator.audience,
            "country": creator.country
        }
        
        scan_statuses[creator.email] = {"status": "generating", "progress": 85}
        brief = generate_personalized_brief(creator_dict, trends_dicts)
        brief_trends = brief["brief_trends"]
        
        if len(brief_trends) < 3:
            logger.error("Failed to compile 3 trend opportunities.")
            scan_statuses[creator.email] = {"status": "error", "progress": 0}
            return
            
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
            content_3=brief_trends[2]["content"],
            
            trend_4_id=brief_trends[3]["trend_id"] if len(brief_trends) > 3 else None,
            trend_4_title=brief_trends[3]["title"] if len(brief_trends) > 3 else None,
            trend_4_score=brief_trends[3]["score"] if len(brief_trends) > 3 else None,
            trend_4_growth=brief_trends[3]["growth"] if len(brief_trends) > 3 else None,
            content_4=brief_trends[3]["content"] if len(brief_trends) > 3 else None,
            
            trend_5_id=brief_trends[4]["trend_id"] if len(brief_trends) > 4 else None,
            trend_5_title=brief_trends[4]["title"] if len(brief_trends) > 4 else None,
            trend_5_score=brief_trends[4]["score"] if len(brief_trends) > 4 else None,
            trend_5_growth=brief_trends[4]["growth"] if len(brief_trends) > 4 else None,
            content_5=brief_trends[4]["content"] if len(brief_trends) > 4 else None
        )
        
        db.add(db_brief)
        db.commit()
        
        # Step 4: Dispatch email briefing (HTML) & update separate niche index.html
        send_daily_brief_email(creator_dict, brief_trends)
        try:
            write_niche_index_html(creator.niche, raw_trends, brief_trends=brief_trends)
        except Exception as export_err:
            logger.warning(f"Failed to export niche HTML for {creator.niche}: {export_err}")
        scan_statuses[creator.email] = {"status": "completed", "progress": 100}


# REST API Endpoints

@app.get("/api/health")
def health_check():
    from brief_generator import get_active_llm_info
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "llm": get_active_llm_info(),
    }

@app.get("/api/news/daily")
def get_daily_news(niche: str = None, country: str = "India", refresh: bool = False):
    """Returns today's live daily news across all quick topics (or a specific niche)."""
    from concurrent.futures import ThreadPoolExecutor
    from scraper import fetch_web_news_data, is_trend_allowed_for_niche

    target_niches = [niche] if niche and niche in ALL_NICHES else ALL_NICHES
    cache_key = f"{country.lower()}::{'ALL' if len(target_niches) > 1 else target_niches[0]}"
    now = time.time()

    if not refresh:
        with _daily_news_cache_lock:
            cached = _daily_news_cache.get(cache_key)
            if cached and (now - cached["ts"] < DAILY_NEWS_TTL_SECONDS):
                return cached["data"]

    def fetch_one(topic: str):
        articles = fetch_web_news_data(topic, limit=6, country=country) or []
        filtered = []
        for art in articles:
            if not is_trend_allowed_for_niche(art["title"], topic, art.get("snippet", "")):
                continue
            filtered.append({
                "niche": topic,
                "title": art["title"],
                "snippet": art.get("snippet", ""),
                "source": art.get("source", "News"),
                "url": art.get("url", ""),
                "display_time": art.get("display_time", "Updated today"),
                "hours_ago": round(art.get("hours_ago", 6.0), 1),
                "freshness_score": art.get("freshness_score", 70),
            })
        return topic, filtered[:4]

    by_niche = {}
    all_items = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for topic, items in pool.map(fetch_one, target_niches):
            by_niche[topic] = items
            all_items.extend(items)

    all_items.sort(key=lambda x: x["hours_ago"])
    payload = {
        "date": datetime.utcnow().date().isoformat(),
        "country": country,
        "updated_at": datetime.utcnow().isoformat() + "Z",
        "topics": ALL_NICHES,
        "items": all_items,
        "by_niche": by_niche,
    }
    with _daily_news_cache_lock:
        _daily_news_cache[cache_key] = {"ts": now, "data": payload}
    if len(target_niches) > 1:
        try:
            export_all_niche_html(by_niche, date_str=payload["date"])
        except Exception as export_err:
            logger.warning(f"Failed to export daily HTML files: {export_err}")
    return payload

@app.post("/api/register", response_model=CreatorResponse)
def register_creator(creator_data: CreatorRegister, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # Check if creator already exists
    existing = db.query(Creator).filter(Creator.email == creator_data.email).first()
    if existing:
        # Update existing profile fields (e.g. for niche quick switching)
        existing.name = creator_data.name
        existing.niche = creator_data.niche
        existing.platform = creator_data.platform
        existing.audience = creator_data.audience
        existing.country = creator_data.country
        db.commit()
        db.refresh(existing)
        
        logger.info(f"Updated existing creator {existing.email} profile. Queuing brief pipeline run in background...")
        scan_statuses[existing.email] = {"status": "scanning", "progress": 15}
        background_tasks.add_task(run_pipeline_in_background, existing.id)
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
    
    # Run pipeline for this creator immediately in a background task so the user transition is instantaneous!
    logger.info(f"Registered new creator {db_creator.email}. Queuing first brief pipeline run in background...")
    scan_statuses[db_creator.email] = {"status": "scanning", "progress": 15}
    background_tasks.add_task(run_pipeline_in_background, db_creator.id)
    
    return db_creator

@app.get("/api/creators")
def list_creators(db: Session = Depends(get_db)):
    return db.query(Creator).all()

def _brief_needs_refresh(brief: DailyBrief | None, creator: Creator) -> bool:
    if not brief:
        return True
    if brief.brief_date < datetime.utcnow().date():
        return True
    brief_niche = ((brief.content_1 or {}).get("category") or "").strip().lower()
    if brief_niche and creator.niche and brief_niche != creator.niche.strip().lower():
        return True
    return False

@app.get("/api/briefs/{creator_email}")
def get_latest_brief(creator_email: str, db: Session = Depends(get_db)):
    creator = db.query(Creator).filter(Creator.email == creator_email).first()
    
    # Auto-register creator if missing in the database (e.g. after a server reset)
    if not creator:
        logger.info(f"Creator {creator_email} not found in database for brief query. Auto-registering.")
        creator = Creator(
            name="Creator",
            email=creator_email,
            niche="Technology",
            platform="LinkedIn",
            audience="Students",
            country="India"
        )
        db.add(creator)
        db.commit()
        db.refresh(creator)
        
    brief = db.query(DailyBrief)\
              .filter(DailyBrief.creator_id == creator.id)\
              .order_by(DailyBrief.sent_at.desc())\
              .first()
              
    if _brief_needs_refresh(brief, creator):
        # Wait on creator lock so concurrent requests don't trigger duplicate pipelines
        lock = _get_creator_lock(creator.id)
        with lock:
            brief = db.query(DailyBrief)\
                      .filter(DailyBrief.creator_id == creator.id)\
                      .order_by(DailyBrief.sent_at.desc())\
                      .first()
            if _brief_needs_refresh(brief, creator):
                logger.info(f"Generating fresh today brief for creator {creator_email}...")
                try:
                    _process_creator_brief(db, creator)
                    brief = db.query(DailyBrief)\
                              .filter(DailyBrief.creator_id == creator.id)\
                              .order_by(DailyBrief.sent_at.desc())\
                              .first()
                except Exception as e:
                    logger.error(f"Error generating brief on the fly: {e}")
            
    # If still not found, construct fallback mock brief dictionary
    if not brief:
        logger.warning(f"Constructing fallback mock brief dictionary for {creator_email}")
        from brief_generator import generate_ai_content_mock
        from scraper import get_trends_for_niche
        mock_raw = get_trends_for_niche(creator.niche)
        
        trends = []
        for idx, rt in enumerate(mock_raw[:3]):
            mock_content = generate_ai_content_mock(rt["title"], {
                "name": creator.name, "email": creator.email, "niche": creator.niche,
                "platform": creator.platform, "audience": creator.audience, "country": creator.country
            }, rt)
            trends.append({
                "trend_id": f"temp_{idx}",
                "title": rt["title"],
                "score": mock_content.get("opportunity_score", 90),
                "growth": rt["google_growth"],
                "content": mock_content
            })
            
        return {
            "id": f"mock_brief_{creator.id}",
            "creator": {
                "name": creator.name,
                "email": creator.email,
                "niche": creator.niche,
                "platform": creator.platform,
                "audience": creator.audience,
                "country": creator.country
            },
            "brief_date": datetime.utcnow().date(),
            "trends": trends,
            "sent_at": datetime.utcnow()
        }
        
    trends = [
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
    ]
    if brief.trend_4_id:
        trends.append({
            "trend_id": brief.trend_4_id,
            "title": brief.trend_4_title,
            "score": brief.trend_4_score,
            "growth": brief.trend_4_growth,
            "content": brief.content_4
        })
    if brief.trend_5_id:
        trends.append({
            "trend_id": brief.trend_5_id,
            "title": brief.trend_5_title,
            "score": brief.trend_5_score,
            "growth": brief.trend_5_growth,
            "content": brief.content_5
        })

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
        "trends": trends,
        "sent_at": brief.sent_at
    }

@app.get("/api/briefs/{creator_email}/html")
def get_latest_brief_html(creator_email: str, db: Session = Depends(get_db)):
    """Renders the HTML email page directly as an API response for previewing."""
    creator = db.query(Creator).filter(Creator.email == creator_email).first()
    
    # Auto-register creator if missing in the database (e.g. after a server reset)
    if not creator:
        logger.info(f"Creator {creator_email} not found in database for HTML preview. Registering default profile.")
        creator = Creator(
            name="Creator",
            email=creator_email,
            niche="Technology",
            platform="LinkedIn",
            audience="Students",
            country="India"
        )
        db.add(creator)
        db.commit()
        db.refresh(creator)
        
    brief = db.query(DailyBrief)\
              .filter(DailyBrief.creator_id == creator.id)\
              .order_by(DailyBrief.sent_at.desc())\
              .first()
              
    if _brief_needs_refresh(brief, creator):
        # Wait on creator lock so concurrent requests don't trigger duplicate pipelines
        lock = _get_creator_lock(creator.id)
        with lock:
            brief = db.query(DailyBrief)\
                      .filter(DailyBrief.creator_id == creator.id)\
                      .order_by(DailyBrief.sent_at.desc())\
                      .first()
            if _brief_needs_refresh(brief, creator):
                logger.info(f"Generating fresh today brief for creator {creator_email}...")
                try:
                    _process_creator_brief(db, creator)
                    brief = db.query(DailyBrief)\
                              .filter(DailyBrief.creator_id == creator.id)\
                              .order_by(DailyBrief.sent_at.desc())\
                              .first()
                except Exception as e:
                    logger.error(f"Error generating brief on the fly: {e}")
            
    # If still not found (e.g., RSS down and no mocks loaded), build high-fidelity fallback preview HTML
    if not brief:
        logger.warning(f"Serving high-fidelity fallback HTML preview for {creator_email}")
        from brief_generator import generate_ai_content_mock
        from scraper import get_trends_for_niche
        mock_raw = get_trends_for_niche(creator.niche)
        brief_trends = []
        for idx, rt in enumerate(mock_raw[:3]):
            mock_content = generate_ai_content_mock(rt["title"], {
                "name": creator.name, "email": creator.email, "niche": creator.niche,
                "platform": creator.platform, "audience": creator.audience, "country": creator.country
            }, rt)
            brief_trends.append({
                "trend_id": f"temp_{idx}",
                "title": rt["title"],
                "score": mock_content.get("opportunity_score", 90),
                "growth": rt["google_growth"],
                "content": mock_content,
                "scores_breakdown": {"competition_level": 40}
            })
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
    if brief.trend_4_id:
        brief_trends.append({
            "trend_id": brief.trend_4_id,
            "title": brief.trend_4_title,
            "score": brief.trend_4_score,
            "growth": brief.trend_4_growth,
            "content": brief.content_4,
            "scores_breakdown": {"competition_level": int(brief.trend_4_score * 0.5)}
        })
    if brief.trend_5_id:
        brief_trends.append({
            "trend_id": brief.trend_5_id,
            "title": brief.trend_5_title,
            "score": brief.trend_5_score,
            "growth": brief.trend_5_growth,
            "content": brief.content_5,
            "scores_breakdown": {"competition_level": int(brief.trend_5_score * 0.5)}
        })
    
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
def trigger_cron_pipeline(background_tasks: BackgroundTasks):
    """Manual trigger endpoint for the Daily Brief generation pipeline."""
    # Runs the pipeline in the background so the HTTP request returns instantly
    background_tasks.add_task(run_pipeline_in_background)
    return {"message": "Daily brief pipeline triggered in background for all registered creators."}
@app.post("/api/chat/stream")
async def chat_stream(chat_req: ChatRequest):
    message = chat_req.message
    currentTrendContext = chat_req.currentTrendContext
    niche = chat_req.niche
    platform = chat_req.platform
    audience = chat_req.audience
    country = chat_req.country
    
    async def event_generator():
        import json
        import asyncio
        import brief_generator
        
        system_instruction = f"""You are INFLUVO AI, an elite creator intelligence assistant.
Your purpose is to help creators discover trends, create content, plan videos, improve editing, grow audiences, and find monetization opportunities.

Capabilities:
1. Trend Intelligence
- Find emerging trends in the user's niche.
- Prioritize trends from the last 24 hours.
- Explain why a trend matters.
- Estimate growth potential.

2. Content Creation
Generate:
- LinkedIn Posts
- Instagram Captions
- Instagram Reels Scripts
- YouTube Video Scripts
- YouTube Shorts Scripts
- X (Twitter) Threads
- Blog Outlines
- Hooks and CTAs

3. Video Creation Assistant
Provide:
- Video Title
- Thumbnail Text
- Thumbnail Concept
- Video Structure
- Intro Hook
- Main Talking Points
- Outro CTA

4. Video Editing Assistant
Suggest:
- Scene-by-scene editing flow
- Visual prompts
- Text overlays
- Audio/music vibe
- Retention hacks

5. Growth & Branding
Identify:
- High-relevance sponsorships
- Brand angles
- Outreach draft templates
- Growth strategy checklists

STRICT RULES:
1. Never provide generic answers. Always personalize based on:
   - Niche: {niche}
   - Platform: {platform}
   - Audience: {audience}
   - Country: {country}
2. If trend data is provided, use ONLY the provided trend data. Do not invent news, statistics, sources, or events.
3. If no recent trend data is available, clearly state: "No verified recent trends available."
4. If a custom slash command is used, trigger the appropriate assistant logic:
   - `/trends [topic]`: Run Trend Intelligence to discover and analyze trends.
   - `/content [topic]`: Generate high-performing content drafts.
   - `/video [topic]`: Provide video titles, hooks, structure, and scripts.
   - `/edit [topic]`: Design a detailed video editing plan (transitions, text overlay, visuals).
   - `/thumbnail [topic]`: Design high-CTR thumbnail concept and copy.
   - `/hashtags [topic]`: Research high-performance hashtags and keywords.
   - `/branddeals [topic]`: Match with relevant brands, sponsorship angles, and write outreach draft.
   - `/calendar [topic]`: Generate a 7-day content distribution schedule.
   - `/growth [topic]`: Produce custom channel growth, audience engagement, and monetization advice.
   - `/viral [topic]`: Apply ultimate viral elements (hooks, retention hacks, timing).

Your output MUST always follow the structured format:
================================================
TREND ANALYSIS
...
================================================
CONTENT CREATION
...
================================================
VIDEO CREATION
...
================================================
VIDEO EDITING PLAN
...
================================================
GROWTH STRATEGY
...
================================================
BRAND MATCHES
...
================================================
"""
        
        try:
            stream_started = False
            if brief_generator.is_gemini_ready():
                prompt = f"System Instruction:\n{system_instruction}\n\n" \
                         f"Current Trend context: [{currentTrendContext}]. User Prompt: {message}\n" \
                         f"User Profile -> Niche: {niche}, Platform: {platform}, Audience: {audience}, Country: {country}"
                
                chunks = await asyncio.to_thread(brief_generator.stream_gemini_response, prompt)
                if chunks:
                    stream_started = True
                    for text in chunks:
                        yield f"data: {json.dumps({'text': text})}\n\n"
                else:
                    logger.warning("Gemini stream unavailable. Falling back to mock stream.")
            
            if not stream_started:
                # Process custom commands dynamically in the fallback mock stream
                msg_strip = message.strip()
                cmd = msg_strip.split(" ")[0].lower() if msg_strip.startswith("/") else None
                topic = " ".join(msg_strip.split(" ")[1:]) if cmd else msg_strip
                if not topic:
                    topic = currentTrendContext
                
                # Check for naming queries
                msg_lower = message.lower()
                if any(x in msg_lower for x in ["who are you", "your name", "introduce", "who is this", "what is your name"]):
                    mock_text = f"### Hello! I am INFLUVO AI, your advanced Creator Growth Assistant ⚡\n\n" \
                                f"I am designed to help creators discover trends, create content, grow their audience, and monetize effectively. I tailor all strategic hooks, scripting, editing plans, and sponsorships specifically for **{niche}** on **{platform}**.\n\n" \
                                f"Try typing one of my 10 creator commands:\n" \
                                f"- `/trends {currentTrendContext}` (Emerging signals & metrics)\n" \
                                f"- `/content {currentTrendContext}` (Custom drafts and posts)\n" \
                                f"- `/video {currentTrendContext}` (Video concepts and outlines)\n" \
                                f"- `/edit {currentTrendContext}` (Scene-by-scene editing flow)\n" \
                                f"- `/thumbnail {currentTrendContext}` (Thumbnail copy & visual concept)\n" \
                                f"- `/hashtags {currentTrendContext}` (High-performance tags)\n" \
                                f"- `/branddeals {currentTrendContext}` (Sponsorship matches & outreach draft)\n" \
                                f"- `/calendar {currentTrendContext}` (7-day content distribution schedule)\n" \
                                f"- `/growth {currentTrendContext}` (Audience engagement & monetization loops)\n" \
                                f"- `/viral {currentTrendContext}` (Viral scripts & retention hacks)"
                else:
                    # Base variables
                    trend_title = topic
                    trend_source = "Scraped Trend Feed"
                    trend_published = "Last 24 Hours"
                    opp_score = 92
                    viral_prob = 91
                    why_it_matters = f"{topic} is scaling rapidly as {audience} in {country} seek workflow improvements on {platform}."
                    
                    hook = f'"Everyone is talking about {topic}, but they are completely missing the real leverage point."'
                    main_content = f"Here is why {topic} is dominating the {niche} space right now. For {audience}, this is a game-changer. Most creators are ignoring it because they think it's too technical, but using simple setup pipelines makes it 10x faster."
                    cta = f"Comment '{niche.upper()}' below and I'll send you the secret template to get started!"
                    hashtags = f"#influvo #{niche.lower()} #{audience.lower()} #{platform.lower()}"
                    
                    video_title = f"How to Leverage {topic} in Under 5 Minutes"
                    thumbnail_text = "10x FASTER"
                    thumbnail_concept = f"Split-screen showing old manual process crossed out in red, and a single green button with {topic} logo and '{thumbnail_text}' text overlay."
                    video_structure = f"0-10 sec Hook: \"Stop doing this manually! Here is the secret tool...\"\n10-30 sec Problem: \"Most {audience} waste hours on legacy setups...\"\n30-60 sec Solution: \"Use this automated {topic} workflow instead...\"\n60-90 sec Example: \"Here is exactly how I built it...\"\n90-120 sec CTA: \"Follow for more real-time {niche} secrets!\""
                    
                    scenes_text = f"Scene 1:\nVisual: Split screen showing a stressed creator on the left and automated template on the right.\nText Overlay: \"THE OLD WAY vs THE NEW WAY\"\nTransition: Whip pan zoom\n\nScene 2:\nVisual: High speed walkthrough of setting up {topic}.\nText Overlay: \"STEP 1: INITIALIZE\"\nTransition: Light leak flash\n\nScene 3:\nVisual: Complete workflow output generation popping up in neon green.\nText Overlay: \"DONE IN 3 SECONDS!\"\nTransition: Glitch cut\n\n"
                    b_roll = "Close-ups of coding editors, fast typing, animated UI charts showing growth spikes."
                    bg_music = "Upbeat lofi tech beats, high energy and rhythmic."
                    retention_techs = "Add a progress countdown bar at the bottom, sound effects on text popups, and cut scene every 2.5 seconds."
                    
                    best_time = f"8:00 AM (Target Country: {country})"
                    target_aud = f"{audience} interested in {niche} optimizations."
                    engagement_strat = "Reply to all comments in the first 60 minutes with a follow-up resource link."
                    monetization = f"Sell premium calendar templates or referral integrations for SaaS platforms in the {niche} niche."
                    
                    brands = "Notion, Grammarly, Vercel, Whoop"
                    collab_angle = f"Create a tutorial showcasing how their tool integrates with {topic} for B2B setups."
                    outreach_msg = f'"Hey team! I\'m creating a video on {topic} for my audience of {audience} in {country}. I\'d love to showcase how [Brand] fits in..."'

                    # Customizations based on the command parsed
                    if cmd == "/trends":
                        opp_score = 96
                        viral_prob = 94
                        why_it_matters = f"## ⚡ Trend Deep Dive for {topic}\n" \
                                          f"- **Niche Alignment**: 100% matched to {niche} trends in {country}.\n" \
                                          f"- **Audience Interest Spike**: 2.5x growth in search query volume over the last 12 hours.\n" \
                                          f"- **Competitor Density**: Extremely low saturation! Only 12 major creators have posted about this on {platform} in {country}.\n" \
                                          f"- **Why it matters**: {audience} are actively looking for simple explanations of {topic}. Explaining it now establishes you as a primary voice in the {niche} space."
                                          
                    elif cmd == "/content":
                        hook = f'"Why does nobody talk about {topic}? Let\'s break down the truth."'
                        main_content = f"### 📝 {platform} Post Draft\n\n" \
                                       f"If you're in the {niche} space, you've probably heard of {topic}.\n" \
                                       f"But if you're like most {audience}, you probably think it's too complex or irrelevant for you.\n\n" \
                                       f"Here is why that's a massive mistake:\n" \
                                       f"1. **Automation**: Saves up to 4 hours per week.\n" \
                                       f"2. **Accessibility**: Modern tools require zero complex setup.\n" \
                                       f"3. **First-Mover Advantage**: Almost nobody in {country} is utilizing this yet.\n\n" \
                                       f"Instead of waiting for the market to get saturated, start integrating {topic} into your daily workflow today."
                        cta = f"👉 DM me the word '{niche.upper()}' and I'll send you my private step-by-step setup guide for free!"
                        hashtags = f"#influvo #{niche.lower()} #{audience.lower()} #{platform.lower()} #growth #{topic.replace(' ', '').lower()}"
                        
                    elif cmd == "/video":
                        video_title = f"The Lazy Way to Master {topic} in 2026"
                        thumbnail_text = "EASY WAY"
                        video_structure = f"### 🎬 Video Narrative Blueprint:\n" \
                                          f"- **0:00 - 0:15 [Hook]**: Show a visual of a complicated setup and say: \"Stop doing this the hard way. Here is how we do {topic} in 3 clicks.\"\n" \
                                          f"- **0:15 - 0:45 [The Problem]**: Explain why standard {niche} workflows are outdated and slow down {audience}.\n" \
                                          f"- **0:45 - 1:30 [The Walkthrough]**: Step-by-step screen share of setting up the tool.\n" \
                                          f"- **1:30 - 2:00 [Result & CTA]**: Show the end output running and say: \"If you want to grow your audience on {platform}, follow for daily guides!\""
                                          
                    elif cmd == "/edit":
                        scenes_text = f"Scene 1 [0-5s]:\nVisual: Fast zoom-in on the creator's face with dramatic sound effect.\nText Overlay: \"STOP WASTING TIME\"\nTransition: Whip pan\n\n" \
                                      f"Scene 2 [5-15s]:\nVisual: B-roll screen recording of {topic} workflow running at 2x speed.\nText Overlay: \"10X FASTER WORKFLOW\"\nTransition: Glitch transition\n\n" \
                                      f"Scene 3 [15-30s]:\nVisual: Creator pointing to the screen with a glowing neon border around the key stats.\nText Overlay: \"THE PROOF\"\nTransition: Slide left\n\n"
                        b_roll = f"Close up keyboard typing, high contrast terminal window, zoom-in on {platform} profile analytics showing green growth arrow."
                        bg_music = "Cyberpunk synthwave, high energy, driving bassline."
                        retention_techs = "Visual pattern interrupt every 2 seconds, text animations styled like terminal outputs, sound effects (woosh, pop, click) on every transition."
                        
                    elif cmd == "/thumbnail":
                        video_title = f"I Automated My Entire Niche With {topic}"
                        thumbnail_text = "BYE BYE MANUAL"
                        thumbnail_concept = f"### 🎨 High-CTR Thumbnail Mockup Design:\n" \
                                            f"- **Background**: Sleek dark-mode interface of {niche} dashboards, blurred out slightly.\n" \
                                            f"- **Foreground (Left)**: Your face with an excited/shocked expression, cut out with a bright yellow outline.\n" \
                                            f"- **Foreground (Right)**: A large green neon badge containing the text '{thumbnail_text}' in a bold Neo-Brutalist sans-serif font.\n" \
                                            f"- **Contrast**: Highly saturated colors (Neon Green #CCFF00, Yellow #FFF066, Black accents) to pop on the {platform} feed."
                                            
                    elif cmd == "/hashtags":
                        hashtags = f"#influvo #{niche.lower()} #{audience.lower()} #{platform.lower()} #viral #{topic.replace(' ', '').lower()} #{country.lower()}tech #creatoreconomy #trends #marketing #productivity #growthmarketing"
                        
                    elif cmd == "/branddeals":
                        brands = f"Notion, Vercel, Zapier, ClickUp, HubSpot ({niche} & Creator productivity tools)"
                        collab_angle = f"Demonstrate how to automate {topic} using their platform, highlighting a 30% speed increase."
                        outreach_msg = f"Subject: Collaboration Idea: Automating {topic} for {audience} in {country}\n\n" \
                                       f"Hey Team!\n\n" \
                                       f"I'm Siva, a content creator in the {niche} niche. My audience is primarily made up of {audience} in {country} who look to my {platform} content for productivity strategies.\n\n" \
                                       f"I am planning a video detailing how to automate {topic} and would love to showcase how your tool makes this process seamless. Based on my analytics, this trend is growing rapidly.\n\n" \
                                       f"Would you be open to a brand sponsorship or affiliate partnership for this content?\n\n" \
                                       f"Best,\nSiva"
                                       
                    elif cmd == "/calendar":
                        best_time = "Daily at 8:30 AM and 5:30 PM (Optimal timezone peaks)"
                        monetization = f"### 📅 7-Day Distribution Schedule:\n" \
                                       f"- **Day 1**: Hook & Concept Post (Platform: {platform}) - Explain the rise of {topic}.\n" \
                                       f"- **Day 2**: 60s Reel/Short (Platform: Instagram/YouTube) - Show the speed difference.\n" \
                                       f"- **Day 3**: Case Study (Platform: {platform}) - Real-world data.\n" \
                                       f"- **Day 4**: Thread (Platform: Twitter/X) - 5 tools to automate the process.\n" \
                                       f"- **Day 5**: Audience Q&A (Platform: Live/Story) - Answer setup issues.\n" \
                                       f"- **Day 6**: Newsletter/Long-form (Platform: Substack/Blog) - Ultimate guide.\n" \
                                       f"- **Day 7**: Call to Action Post (Platform: {platform}) - Lead magnet distribution."
                                       
                    elif cmd == "/growth":
                        target_aud = f"{audience} in {country} seeking to level up in {niche}."
                        engagement_strat = f"### 📈 Growth & Engagement Plan:\n" \
                                           f"1. **The Double-Hook**: Pin a comment explaining a common failure point of {topic} to drive secondary engagement.\n" \
                                           f"2. **Interactive Polls**: Post a follow-up poll asking: 'Which {topic} tool is your favorite?'\n" \
                                           f"3. **Micro-Community**: Invite active commenters to a private Discord/Slack group for creators."
                        monetization = f"1. Sell a $15 'Quickstart Kit' containing templates for {topic}.\n" \
                                       f"2. Add your affiliate links for the featured software tools in your bio."
                                       
                    elif cmd == "/viral":
                        opp_score = 99
                        viral_prob = 98
                        hook = f'"This single {topic} trick is going viral, but 99% of creators are doing it wrong."'
                        thumbnail_text = "VIRAL LOOP"
                        video_title = f"The 1% Secret to {topic} Virality"
                        retention_techs = "Loop the video perfectly so the end CTA flows right back into the opening hook. High pace visual cuts every 1.5 seconds. Animated captions at the center of the screen."
                        b_roll = "Zooming analytics dashboards, high-energy reactions, flashing red alerts, and smooth kinetic text animations."

                    mock_text = f"""================================================
TREND ANALYSIS

Trend: {trend_title}
Source: {trend_source}
Published: {trend_published}
Opportunity Score: {opp_score}/100
Viral Probability: {viral_prob}%

Why This Trend Matters:
{why_it_matters}

================================================
CONTENT CREATION

Hook:
{hook}

Main Content:
{main_content}

Call To Action:
{cta}

Hashtags:
{hashtags}

================================================
VIDEO CREATION

Video Title:
{video_title}

Thumbnail Text:
{thumbnail_text}

Thumbnail Concept:
{thumbnail_concept}

Video Structure:
{video_structure}

================================================
VIDEO EDITING PLAN

{scenes_text}B-Roll Suggestions:
{b_roll}

Background Music Style:
{bg_music}

Retention Techniques:
{retention_techs}

================================================
GROWTH STRATEGY

Best Posting Time:
{best_time}

Target Audience:
{target_aud}

Engagement Strategy:
{engagement_strat}

Monetization Opportunity:
{monetization}

================================================
BRAND MATCHES

Relevant Brands:
{brands}

Collaboration Angle:
{collab_angle}

Outreach Message:
{outreach_msg}
"""
                
                words = mock_text.split(" ")
                chunk_size = 5
                for i in range(0, len(words), chunk_size):
                    chunk = " ".join(words[i:i+chunk_size]) + " "
                    yield f"data: {json.dumps({'text': chunk})}\n\n"
                    await asyncio.sleep(0.08)
                    
            yield "data: [DONE]\n\n"
        except Exception as e:
            logger.error(f"Gemini Stream Error: {e}")
            yield f"data: {json.dumps({'error': 'Failed to complete streaming chunk allocation.'})}\n\n"
            yield "data: [DONE]\n\n"
            
    return StreamingResponse(event_generator(), media_type="text/event-stream")


# ========================================================
# ADDITIONAL PRODUCTION-GRADE CORE ENGINES ENDPOINTS
# ========================================================

class NewsletterSubscribeSchema(BaseModel):
    email: EmailStr
    name: str = "Subscriber"
    niche: str = "Technology"
    platform: str = "LinkedIn"
    audience: str = "General"
    country: str = "India"

@app.post("/api/newsletter/subscribe")
def newsletter_subscribe(sub_data: NewsletterSubscribeSchema, db: Session = Depends(get_db)):
    # Check if creator already exists
    existing = db.query(Creator).filter(Creator.email == sub_data.email).first()
    if existing:
        existing.name = sub_data.name
        existing.niche = sub_data.niche
        existing.platform = sub_data.platform
        existing.audience = sub_data.audience
        existing.country = sub_data.country
        db.commit()
        db.refresh(existing)
        logger.info(f"Updated subscription for {existing.email}.")
        return {"status": "success", "message": f"Updated subscription for {existing.email}", "creator": existing}
    
    db_creator = Creator(
        name=sub_data.name,
        email=sub_data.email,
        niche=sub_data.niche,
        platform=sub_data.platform,
        audience=sub_data.audience,
        country=sub_data.country
    )
    db.add(db_creator)
    db.commit()
    db.refresh(db_creator)
    logger.info(f"New newsletter subscription registered: {db_creator.email}")
    return {"status": "success", "message": f"Subscribed {db_creator.email} to newsletter", "creator": db_creator}

@app.post("/api/newsletter/trigger-daily")
def trigger_daily_newsletter(background_tasks: BackgroundTasks):
    """Triggers the Daily newsletter email dispatch pipeline for all subscribed creators."""
    background_tasks.add_task(run_pipeline_in_background)
    return {"message": "Daily newsletter brief generation pipeline successfully triggered in the background."}

@app.get("/api/scan/status/{creator_email}")
def get_scan_status(creator_email: str):
    """Returns the current real-time scanning progress of a creator's brief."""
    status = scan_statuses.get(creator_email, {"status": "idle", "progress": 0})
    return status

@app.websocket("/api/chat/ws")
async def chat_websocket(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")
            currentTrendContext = data.get("currentTrendContext", "General")
            niche = data.get("niche", "Technology")
            platform = data.get("platform", "LinkedIn")
            audience = data.get("audience", "Students")
            country = data.get("country", "India")
            
            # Format the system instruction exactly like in the SSE stream
            system_instruction = f"""You are INFLUVO AI, an elite creator intelligence assistant.
Your purpose is to help creators discover trends, create content, plan videos, improve editing, grow audiences, and find monetization opportunities.

Capabilities:
1. Trend Intelligence
- Find emerging trends in the user's niche.
- Prioritize trends from the last 24 hours.
- Explain why a trend matters.
- Estimate growth potential.

2. Content Creation
Generate:
- LinkedIn Posts
- Instagram Captions
- Instagram Reels Scripts
- YouTube Video Scripts
- YouTube Shorts Scripts
- X (Twitter) Threads
- Blog Outlines
- Hooks and CTAs

3. Video Creation Assistant
Provide:
- Video Title
- Thumbnail Text
- Thumbnail Concept
- Video Structure
- Intro Hook
- Main Talking Points
- Outro CTA

4. Video Editing Assistant
Suggest:
- Scene-by-scene editing flow
- Visual prompts
- Text overlays
- Audio/music vibe
- Retention hacks

5. Growth & Branding
Identify:
- High-relevance sponsorships
- Brand angles
- Outreach draft templates
- Growth strategy checklists

STRICT RULES:
1. Never provide generic answers. Always personalize based on:
   - Niche: {niche}
   - Platform: {platform}
   - Audience: {audience}
   - Country: {country}
2. If trend data is provided, use ONLY the provided trend data. Do not invent news, statistics, sources, or events.
3. If no recent trend data is available, clearly state: "No verified recent trends available."
4. If a custom slash command is used, trigger the appropriate assistant logic:
   - `/trends [topic]`: Run Trend Intelligence to discover and analyze trends.
   - `/content [topic]`: Generate high-performing content drafts.
   - `/video [topic]`: Provide video titles, hooks, structure, and scripts.
   - `/edit [topic]`: Design a detailed video editing plan (transitions, text overlay, visuals).
   - `/thumbnail [topic]`: Design high-CTR thumbnail concept and copy.
   - `/hashtags [topic]`: Research high-performance hashtags and keywords.
   - `/branddeals [topic]`: Match with relevant brands, sponsorship angles, and write outreach draft.
   - `/calendar [topic]`: Generate a 7-day content distribution schedule.
   - `/growth [topic]`: Produce custom channel growth, audience engagement, and monetization advice.
   - `/viral [topic]`: Apply ultimate viral elements (hooks, retention hacks, timing).

Your output MUST always follow the structured format:
================================================
TREND ANALYSIS
...
================================================
CONTENT CREATION
...
================================================
VIDEO CREATION
...
================================================
VIDEO EDITING PLAN
...
================================================
GROWTH STRATEGY
...
================================================
BRAND MATCHES
...
================================================
"""
            import json
            import asyncio
            import brief_generator
            
            stream_started = False
            if brief_generator.is_gemini_ready():
                prompt = f"System Instruction:\n{system_instruction}\n\n" \
                         f"Current Trend context: [{currentTrendContext}]. User Prompt: {message}\n" \
                         f"User Profile -> Niche: {niche}, Platform: {platform}, Audience: {audience}, Country: {country}"
                
                chunks = await asyncio.to_thread(brief_generator.stream_gemini_response, prompt)
                if chunks:
                    stream_started = True
                    for text in chunks:
                        await websocket.send_json({"text": text})
            
            if not stream_started:
                # Custom mock stream logic
                msg_strip = message.strip()
                cmd = msg_strip.split(" ")[0].lower() if msg_strip.startswith("/") else None
                topic = " ".join(msg_strip.split(" ")[1:]) if cmd else msg_strip
                if not topic:
                    topic = currentTrendContext
                
                msg_lower = message.lower()
                if any(x in msg_lower for x in ["who are you", "your name", "introduce", "who is this", "what is your name"]):
                    mock_text = f"### Hello! I am INFLUVO AI, your advanced Creator Growth Assistant ⚡\n\n" \
                                f"I am designed to help creators discover trends, create content, grow their audience, and monetize effectively. I tailor all strategic hooks, scripting, editing plans, and sponsorships specifically for **{niche}** on **{platform}**.\n\n" \
                                f"Try typing one of my 10 creator commands:\n" \
                                f"- `/trends {currentTrendContext}`\n- `/content {currentTrendContext}`\n- `/video {currentTrendContext}`\n- `/edit {currentTrendContext}`\n- `/thumbnail {currentTrendContext}`\n- `/hashtags {currentTrendContext}`\n- `/branddeals {currentTrendContext}`\n- `/calendar {currentTrendContext}`\n- `/growth {currentTrendContext}`\n- `/viral {currentTrendContext}`"
                else:
                    mock_text = f"### WebSocket Live Response for: {topic} (Niche: {niche})\n\n" \
                                f"================================================\n" \
                                f"TREND ANALYSIS\n" \
                                f"Trend: {topic}\n" \
                                f"Opportunity Score: 92/100\n" \
                                f"Why: Rapidly scaling query volumes among {audience} in {country}.\n\n" \
                                f"================================================\n" \
                                f"CONTENT CREATION\n" \
                                f"Hook: \"Stop doing this manually! Here is the secret workflow...\"\n" \
                                f"Main Content: Master {topic} in under 5 minutes with our automated pipelines.\n" \
                                f"CTA: Comment '{niche.upper()}' and I'll DM you the template!\n\n" \
                                f"================================================\n" \
                                f"VIDEO CREATION\n" \
                                f"Title: The Lazy Way to Master {topic}\n" \
                                f"Thumbnail Concept: Neon Green Brutalist card reading '10x FASTER'.\n" \
                                f"Structure: Hook (0-15s), Problem (15-45s), Demo (45-90s), CTA (90-120s).\n"
                
                words = mock_text.split(" ")
                chunk_size = 5
                for i in range(0, len(words), chunk_size):
                    chunk = " ".join(words[i:i+chunk_size]) + " "
                    await websocket.send_json({"text": chunk})
                    await asyncio.sleep(0.08)
                    
            await websocket.send_json({"text": "[DONE]"})
            
    except WebSocketDisconnect:
        logger.info("WebSocket chatbot disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")

