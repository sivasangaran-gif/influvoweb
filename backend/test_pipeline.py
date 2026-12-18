import sys
import os

# Append current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import init_db, SessionLocal, Creator, DailyBrief, Trend
from main import run_intelligence_brief_pipeline

def test_pipeline():
    print("Initializing test database...")
    init_db()
    
    db = SessionLocal()
    
    # 1. Clean existing test data
    print("Cleaning old test records...")
    db.query(DailyBrief).delete()
    db.query(Trend).delete()
    db.query(Creator).filter(Creator.email == "test@example.com").delete()
    db.commit()
    
    # 2. Add test creator
    print("Creating test creator...")
    test_creator = Creator(
        name="Hackathon Competitor",
        email="test@example.com",
        niche="Technology",
        platform="LinkedIn",
        audience="Students",
        country="India"
    )
    db.add(test_creator)
    db.commit()
    db.refresh(test_creator)
    
    print(f"Created creator ID: {test_creator.id}")
    
    # 3. Trigger pipeline
    print("Running pipeline for the test creator...")
    run_intelligence_brief_pipeline(db, test_creator.id)
    
    # 4. Assert brief was created
    brief = db.query(DailyBrief).filter(DailyBrief.creator_id == test_creator.id).first()
    assert brief is not None, "Error: Daily Brief was not generated."
    
    print("\nPIPELINE TEST SUCCESSFUL!")
    print(f"Trend 1: {brief.trend_1_title} (Score: {brief.trend_1_score}/100, Growth: +{brief.trend_1_growth}%)")
    print(f"Trend 2: {brief.trend_2_title} (Score: {brief.trend_2_score}/100, Growth: +{brief.trend_2_growth}%)")
    print(f"Trend 3: {brief.trend_3_title} (Score: {brief.trend_3_score}/100, Growth: +{brief.trend_3_growth}%)")
    if brief.trend_4_id:
        print(f"Trend 4: {brief.trend_4_title} (Score: {brief.trend_4_score}/100, Growth: +{brief.trend_4_growth}%)")
    if brief.trend_5_id:
        print(f"Trend 5: {brief.trend_5_title} (Score: {brief.trend_5_score}/100, Growth: +{brief.trend_5_growth}%)")
    print(f"Rendered HTML stored in backend/latest_brief.html")
    
    db.close()

if __name__ == "__main__":
    test_pipeline()
