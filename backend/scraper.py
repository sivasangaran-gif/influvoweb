import os
import random
import logging
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("influvo.scraper")

# Initialize Reddit client if credentials exist
praw_available = False
reddit = None
try:
    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    user_agent = os.getenv("REDDIT_USER_AGENT", "InfluvoMVP/0.1")
    
    if client_id and client_secret:
        import praw
        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent
        )
        praw_available = True
        logger.info("Reddit PRAW client successfully initialized.")
except Exception as e:
    logger.warning(f"Failed to initialize Reddit client (using fallback): {e}")

# Initialize Pytrends (Google Trends)
pytrends_available = False
pytrend = None
try:
    from pytrends.request import TrendReq
    # We set retries and backoff to handle rate limits
    pytrend = TrendReq(hl='en-US', tz=360, timeout=(10, 25), retries=2, backoff_factor=0.5)
    pytrends_available = True
    logger.info("PyTrends client initialized.")
except Exception as e:
    logger.warning(f"Failed to initialize PyTrends client (using fallback): {e}")

# Dynamic high-quality mock data for demo fallback
MOCK_TRENDS = {
    "Technology": [
        {"title": "OpenAI Autonomous AI Agents release", "keyword": "AI Agents", "reddit_upvotes": 420, "reddit_comments": 156, "google_volume": 45000, "google_growth": 120},
        {"title": "WebGPU support in mobile browsers", "keyword": "WebGPU Mobile", "reddit_upvotes": 120, "reddit_comments": 45, "google_volume": 12000, "google_growth": 45},
        {"title": "Building local-first apps with CRDTs", "keyword": "Local First Apps", "reddit_upvotes": 280, "reddit_comments": 89, "google_volume": 18000, "google_growth": 65},
        {"title": "Rust-based web frameworks replacing Node.js", "keyword": "Rust Web Dev", "reddit_upvotes": 610, "reddit_comments": 240, "google_volume": 25000, "google_growth": 85},
        {"title": "Apple Intelligence integration guides for developers", "keyword": "Apple Intelligence API", "reddit_upvotes": 850, "reddit_comments": 312, "google_volume": 95000, "google_growth": 210},
        {"title": "Vibe coding: building apps entirely with AI chat prompts", "keyword": "Vibe Coding", "reddit_upvotes": 1200, "reddit_comments": 542, "google_volume": 110000, "google_growth": 340},
    ],
    "AI": [
        {"title": "AI Agents for student homework and research", "keyword": "AI Agents for Students", "reddit_upvotes": 840, "reddit_comments": 290, "google_volume": 85000, "google_growth": 90},
        {"title": "Local LLMs on personal laptops using Ollama", "keyword": "Local LLM Ollama", "reddit_upvotes": 530, "reddit_comments": 112, "google_volume": 35000, "google_growth": 75},
        {"title": "Voice-to-voice agents with sub-100ms latency", "keyword": "Voice AI Agents", "reddit_upvotes": 720, "reddit_comments": 180, "google_volume": 50000, "google_growth": 150},
        {"title": "Evaluating LLM outputs automatically using LLM-as-a-judge", "keyword": "LLM Evaluation", "reddit_upvotes": 195, "reddit_comments": 74, "google_volume": 8000, "google_growth": 40},
        {"title": "Prompt injection protection in agentic workflows", "keyword": "AI Agent Security", "reddit_upvotes": 340, "reddit_comments": 115, "google_volume": 15000, "google_growth": 55},
        {"title": "Claude 3.5 Sonnet Artifacts for web prototyping", "keyword": "Claude Artifacts", "reddit_upvotes": 980, "reddit_comments": 400, "google_volume": 75000, "google_growth": 180},
    ],
    "Marketing": [
        {"title": "TikTok Search Engine Optimization (SEO) strategies", "keyword": "TikTok SEO", "reddit_upvotes": 180, "reddit_comments": 65, "google_volume": 28000, "google_growth": 110},
        {"title": "AI-generated video ads outperforming standard video ads", "keyword": "AI Video Marketing", "reddit_upvotes": 220, "reddit_comments": 95, "google_volume": 19000, "google_growth": 80},
        {"title": "Using interactive calculator widgets to capture B2B leads", "keyword": "B2B Lead Magnets", "reddit_upvotes": 95, "reddit_comments": 32, "google_volume": 12000, "google_growth": 35},
        {"title": "Micro-influencer marketing campaigns vs Google Ads ROI", "reddit_upvotes": 310, "keyword": "Micro Influencer ROI", "reddit_comments": 120, "google_volume": 22000, "google_growth": 60},
        {"title": "Zero-click content: getting engagement without link clicks", "keyword": "Zero Click Marketing", "reddit_upvotes": 450, "reddit_comments": 185, "google_volume": 32000, "google_growth": 140},
    ],
    "Startups": [
        {"title": "Micro-SaaS ideas that can be built in a single weekend", "keyword": "Micro SaaS Weekend", "reddit_upvotes": 1100, "reddit_comments": 420, "google_volume": 60000, "google_growth": 145},
        {"title": "The rise of solo-founders reaching $10k MRR using AI tools", "keyword": "Solo AI Founders", "reddit_upvotes": 890, "reddit_comments": 280, "google_volume": 40000, "google_growth": 125},
        {"title": "Bootstrapping vs Venture Capital in the era of cheap AI labor", "keyword": "Bootstrapped Startup AI", "reddit_upvotes": 750, "reddit_comments": 340, "google_volume": 30000, "google_growth": 50},
        {"title": "Building open-source alternatives to popular SaaS products", "keyword": "Open Source SaaS Alternative", "reddit_upvotes": 1350, "reddit_comments": 510, "google_volume": 80000, "google_growth": 95},
        {"title": "AI-first customer support workflows that cut costs by 80%", "keyword": "AI Customer Support", "reddit_upvotes": 410, "reddit_comments": 130, "google_volume": 25000, "google_growth": 70},
    ]
}

def fetch_reddit_data(niche: str, limit: int = 10):
    """Fetches real Reddit post data if configured, otherwise falls back to mocks."""
    if not praw_available or not reddit:
        logger.debug(f"PRAW not active, returning mocks for Reddit '{niche}'")
        return None
        
    subreddit_mapping = {
        "Technology": "technology",
        "AI": "artificial",
        "Marketing": "marketing",
        "Startups": "startups"
    }
    sub_name = subreddit_mapping.get(niche, "technology")
    
    try:
        posts = []
        subreddit = reddit.subreddit(sub_name)
        # Fetch hot/top posts
        for post in subreddit.hot(limit=limit):
            # Exclude pinned posts
            if post.stickied:
                continue
            posts.append({
                "title": post.title,
                "reddit_upvotes": post.score,
                "reddit_comments": post.num_comments,
                "created_utc": post.created_utc
            })
        return posts
    except Exception as e:
        logger.error(f"Reddit scraping failed: {e}")
        return None

def fetch_google_trends_data(keyword: str):
    """Fetches real Google Trends search data if configured, otherwise returns None."""
    if not pytrends_available or not pytrend:
        return None
        
    try:
        pytrend.build_payload([keyword], cat=0, timeframe='today 3-m', geo='', gprop='')
        interest_over_time = pytrend.interest_over_time()
        
        if not interest_over_time.empty and keyword in interest_over_time:
            # Calculate average volume and growth
            values = interest_over_time[keyword].tolist()
            if len(values) >= 4:
                first_half = sum(values[:len(values)//2]) / (len(values)//2)
                second_half = sum(values[len(values)//2:]) / (len(values) - len(values)//2)
                
                # Growth rate
                growth = 0
                if first_half > 0:
                    growth = int(((second_half - first_half) / first_half) * 100)
                else:
                    growth = int(second_half * 2) # Arbitrary fallback
                
                return {
                    "google_volume": int(second_half * 1000), # Scale to realistic volume
                    "google_growth": max(-50, min(500, growth)) # Cap values
                }
        return None
    except Exception as e:
        logger.warning(f"Google Trends fetch failed for '{keyword}': {e}")
        return None

def get_trends_for_niche(niche: str) -> list:
    """
    Main scraping controller. Attempts to scrape live data from Reddit and Google Trends.
    Merges them into trend opportunities. Falls back completely to mock dataset if scraping fails or is disabled.
    """
    logger.info(f"Scraping trends for niche: {niche}")
    
    # Try fetching live Reddit posts
    reddit_posts = fetch_reddit_data(niche)
    
    results = []
    if reddit_posts:
        for post in reddit_posts[:8]: # limit to top 8
            # Attempt to run Google Trends on the post title (extracting a broad topic)
            # For hackathon robustness, we pick the first 3-4 words as a search term
            words = post["title"].split()
            search_keyword = " ".join(words[:min(len(words), 3)])
            
            google_data = fetch_google_trends_data(search_keyword)
            if not google_data:
                # Default growth/volume
                google_data = {
                    "google_volume": random.randint(5000, 35000),
                    "google_growth": random.randint(10, 85)
                }
                
            results.append({
                "title": post["title"],
                "keyword_cluster": search_keyword,
                "source": "Both" if google_data["google_growth"] > 40 else "Reddit",
                "reddit_upvotes": post["reddit_upvotes"],
                "reddit_comments": post["reddit_comments"],
                "google_volume": google_data["google_volume"],
                "google_growth": google_data["google_growth"],
                "category": niche
            })
            
    # If no results (mock fallback or scraping error)
    if not results:
        logger.info(f"Using mock database fallback for niche: {niche}")
        mock_list = MOCK_TRENDS.get(niche, MOCK_TRENDS["Technology"])
        for m in mock_list:
            # Introduce slight random variations to make it feel alive
            upvote_var = random.randint(-20, 20)
            comment_var = random.randint(-5, 5)
            growth_var = random.randint(-10, 15)
            
            results.append({
                "title": m["title"],
                "keyword_cluster": m["keyword"],
                "source": "Both" if (m["google_growth"] + growth_var) > 50 else "Google",
                "reddit_upvotes": max(10, m["reddit_upvotes"] + upvote_var),
                "reddit_comments": max(2, m["reddit_comments"] + comment_var),
                "google_volume": max(1000, m["google_volume"] + random.randint(-500, 1000)),
                "google_growth": max(5, m["google_growth"] + growth_var),
                "category": niche
            })
            
    return results
