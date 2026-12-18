import os
import uuid
import tempfile
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, ForeignKey, Date, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from dotenv import load_dotenv

load_dotenv()

# Determine database URL: check SUPABASE_DB_URL, DATABASE_URL, or fallback to SQLite
DB_URL = os.getenv("DATABASE_URL") or os.getenv("SUPABASE_DB_URL")
if not DB_URL:
    if os.getenv("VERCEL"):
        # Vercel serverless functions have a read-only filesystem except temp dir (/tmp)
        tmp_db = os.path.join(tempfile.gettempdir(), "influvo_v3.db").replace("\\", "/")
        DB_URL = f"sqlite:///{tmp_db}"
    else:
        # Local fallback sqlite file
        DB_URL = "sqlite:///influvo_v3.db"

# Create Engine
# If SQLite, add connect_args to allow multithreading (needed for FastAPI async requests)
if DB_URL.startswith("sqlite"):
    engine = create_engine(DB_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DB_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Utility to generate string UUIDs
def generate_uuid():
    return str(uuid.uuid4())

class Creator(Base):
    __tablename__ = "creators"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    niche = Column(String(50), nullable=False) # e.g. Technology, Marketing, Startups, AI
    platform = Column(String(50), nullable=False) # e.g. LinkedIn, YouTube, Instagram, Twitter
    audience = Column(String(100), nullable=False) # e.g. Students, Professionals, Marketers
    country = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    briefs = relationship("DailyBrief", back_populates="creator")

class Trend(Base):
    __tablename__ = "trends"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    title = Column(String(200), nullable=False)
    keyword_cluster = Column(String(100), nullable=False) # e.g. "AI Agents"
    source = Column(String(50), nullable=False) # e.g. "Reddit", "Google", "Both"
    reddit_upvotes = Column(Integer, default=0)
    reddit_comments = Column(Integer, default=0)
    google_search_volume = Column(Integer, default=0)
    google_growth = Column(Integer, default=0) # Percentage growth
    category = Column(String(50), nullable=False) # e.g. Technology, Startups, Marketing
    hours_ago = Column(Float, nullable=True)
    freshness_score = Column(Integer, nullable=True)
    display_time = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class OpportunityScore(Base):
    __tablename__ = "opportunity_scores"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    trend_id = Column(String(36), ForeignKey("trends.id", ondelete="CASCADE"), nullable=False)
    creator_id = Column(String(36), ForeignKey("creators.id", ondelete="CASCADE"), nullable=False)
    audience_match = Column(Integer, nullable=False) # 0-100
    search_growth = Column(Integer, nullable=False) # 0-100
    engagement_growth = Column(Integer, nullable=False) # 0-100
    monetization_potential = Column(Integer, nullable=False) # 0-100
    competition_level = Column(Integer, nullable=False) # 0-100
    final_score = Column(Integer, nullable=False) # 0-100
    created_at = Column(DateTime, default=datetime.utcnow)

class DailyBrief(Base):
    __tablename__ = "daily_briefs"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    creator_id = Column(String(36), ForeignKey("creators.id", ondelete="CASCADE"), nullable=False)
    brief_date = Column(Date, default=datetime.utcnow().date)
    
    # Store top 3 trends and their associated ready-to-post content
    trend_1_id = Column(String(36), nullable=False)
    trend_1_title = Column(String(200), nullable=False)
    trend_1_score = Column(Integer, nullable=False)
    trend_1_growth = Column(Integer, nullable=False)
    content_1 = Column(JSON, nullable=False) # Stores JSON with YouTube, LinkedIn, Instagram copy
    
    trend_2_id = Column(String(36), nullable=False)
    trend_2_title = Column(String(200), nullable=False)
    trend_2_score = Column(Integer, nullable=False)
    trend_2_growth = Column(Integer, nullable=False)
    content_2 = Column(JSON, nullable=False)
    
    trend_3_id = Column(String(36), nullable=False)
    trend_3_title = Column(String(200), nullable=False)
    trend_3_score = Column(Integer, nullable=False)
    trend_3_growth = Column(Integer, nullable=False)
    content_3 = Column(JSON, nullable=False)
    
    trend_4_id = Column(String(36), nullable=True)
    trend_4_title = Column(String(200), nullable=True)
    trend_4_score = Column(Integer, nullable=True)
    trend_4_growth = Column(Integer, nullable=True)
    content_4 = Column(JSON, nullable=True)
    
    trend_5_id = Column(String(36), nullable=True)
    trend_5_title = Column(String(200), nullable=True)
    trend_5_score = Column(Integer, nullable=True)
    trend_5_growth = Column(Integer, nullable=True)
    content_5 = Column(JSON, nullable=True)
    
    sent_at = Column(DateTime, default=datetime.utcnow)

    creator = relationship("Creator", back_populates="briefs")

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
