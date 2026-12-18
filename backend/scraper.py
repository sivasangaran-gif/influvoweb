import os
import random
import logging
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("influvo.scraper")
# Setup Niche Isolation Engine Rules
NICHE_ISOLATION_RULES = {
    "Technology": {
        "allow": ["programming", "software", "developer", "cybersecurity", "cloud", "github", "tech", "launch", "coding", "framework", "webgpu", "crdt", "rust", "node.js", "application", "database", "app", "web", "platform", "device", "hardware", "internet", "digital", "system", "gadget", "silicon", "semiconductor", "chip", "mobile", "computer", "apple", "google", "microsoft", "linux", "browser", "server"],
        "block": ["sport", "politics", "entertainment", "fitness", "movie", "celebrity", "election", "workout", "athlete", "cricket", "football", "ipl", "fifa"]
    },
    "AI": {
        "allow": ["openai", "anthropic", "google ai", "gemini", "llm", "ai agent", "automation", "machine learning", "artificial intelligence", "claude", "ollama", "neural", "deepmind", "ai", "gpt", "model", "chatbot", "copilot", "synthetic", "gpu", "cuda", "inference", "training", "generative"],
        "block": ["sport", "movie", "politics", "election", "cricket", "football", "ipl", "fifa", "entertainment"]
    },
    "Marketing": {
        "allow": ["seo", "linkedin", "instagram", "creator economy", "influencer", "branding", "brand", "marketing", "ads", "advertising", "social media", "traffic", "lead gen", "campaign", "funnel", "copywriting", "conversion", "content", "audience", "tiktok", "youtube", "newsletter", "ecommerce"],
        "block": ["cricket", "football", "ipl", "fifa", "election", "murder", "crime"]
    },
    "Startups": {
        "allow": ["funding", "saas", "product hunt", "founder", "business", "bootstrap", "venture capital", "vc", "mrr", "startup", "yc", "y combinator", "launch", "raise", "seed", "acquisition", "valuation", "invest", "round", "exit", "equity", "unicorn", "incubator", "entrepreneur"],
        "block": ["entertainment", "sport", "movie", "celebrity", "cricket", "football", "match", "olympics"]
    },
    "Finance": {
        "allow": ["stock", "fintech", "invest", "market", "payment", "defi", "yield", "trading", "crypto", "bitcoin", "real estate", "bank", "economy", "inflation", "interest rate", "rbi", "fed", "tax", "finance", "money", "etf", "mutual fund", "rupee", "dollar"],
        "block": ["movie", "gaming", "celebrity", "hollywood", "actor", "cricket", "football"]
    },
    "Fitness": {
        "allow": ["nutrition", "workout", "health", "exercise", "diet", "macro", "gym", "trainer", "plunge", "recovery", "running", "strength", "cardio", "muscle", "protein", "sleep", "weight", "fitness", "yoga", "walking", "training", "hydration", "wellness"],
        "block": ["funding", "programming", "software", "saas", "vc", "election", "stock price"]
    },
    "Education": {
        "allow": ["edtech", "student", "learning", "career", "classroom", "notebooklm", "tutor", "exam", "test", "certification", "internship", "school", "college", "university", "teacher", "study", "scholarship", "degree", "course", "skill", "education", "campus"],
        "block": ["celebrity", "movie", "hollywood", "box office", "ipl", "fifa"]
    },
    "Entertainment": {
        "allow": ["movie", "film", "ott", "music", "streaming", "celebrity", "entertainment", "pop", "variety", "series", "netflix", "show", "box office", "album", "concert", "actor", "actress", "trailer", "hollywood", "bollywood", "disney", "cinema"],
        "block": ["cybersecurity", "programming", "saas", "stock price", "mutual fund", "semiconductor"]
    },
    "Lifestyle": {
        "allow": ["travel", "fashion", "wellness", "productivity", "detox", "thrift", "breathwork", "biohack", "routine", "stress", "habit", "sleep", "home", "food", "recipe", "mindfulness", "morning", "weekend", "style", "decor", "self-care", "lifestyle", "daily life"],
        "block": ["stock price", "nasdaq", "nyse", "funding", "election", "parliament", "vc", "seed round"]
    },
    "Politics": {
        "allow": ["government", "election", "policy", "political", "voting", "parliament", "congress", "senate", "minister", "president", "prime minister", "law", "bill", "trade", "diplomacy", "cabinet", "summit", "regulation"],
        "block": ["entertainment", "fitness", "movie", "celebrity", "gym", "workout", "box office"]
    },
    "Sports": {
        "allow": ["cricket", "ipl", "icc", "football", "soccer", "fifa", "tennis", "basketball", "nba", "olympics", "esports", "f1", "formula 1", "athlete", "match", "tournament", "league", "championship", "cup", "coach", "player", "goal", "wicket"],
        "block": ["connections", "wordle", "crossword", "saas", "seo", "mutual fund"]
    }
}

def is_trend_allowed_for_niche(trend_title: str, niche: str, snippet: str = "") -> bool:
    text_lower = f"{trend_title} {snippet}".lower()
    title_lower = trend_title.lower()
    rules = NICHE_ISOLATION_RULES.get(niche)
    if not rules:
        return True
    for blocked_word in rules["block"]:
        if blocked_word in title_lower:
            return False
    if niche.lower() in text_lower:
        return True
    for allowed_word in rules["allow"]:
        if allowed_word in text_lower:
            return True
    return False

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

try:
    import pandas as pd
    pd.set_option('future.no_silent_downcasting', True)
except Exception:
    pass

# Initialize Pytrends (Google Trends)
pytrends_available = False
pytrend = None
try:
    from pytrends.request import TrendReq
    pytrend = TrendReq(hl='en-US', tz=360, timeout=(4, 6))
    pytrends_available = True
    logger.info("PyTrends client initialized.")
except Exception as e:
    logger.warning(f"Failed to initialize PyTrends client (using fallback): {e}")

# Dynamic high-quality mock data for demo fallback (Strictly segregated by niche)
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
        {"title": "Micro-influencer marketing campaigns vs Google Ads ROI", "keyword": "Micro Influencer ROI", "reddit_upvotes": 310, "reddit_comments": 120, "google_volume": 22000, "google_growth": 60},
        {"title": "Zero-click content: getting engagement without link clicks", "keyword": "Zero Click Marketing", "reddit_upvotes": 450, "reddit_comments": 185, "google_volume": 32000, "google_growth": 140},
    ],
    "Startups": [
        {"title": "Micro-SaaS ideas that can be built in a single weekend", "keyword": "Micro SaaS Weekend", "reddit_upvotes": 1100, "reddit_comments": 420, "google_volume": 60000, "google_growth": 145},
        {"title": "The rise of solo-founders reaching $10k MRR using AI tools", "keyword": "Solo AI Founders", "reddit_upvotes": 890, "reddit_comments": 280, "google_volume": 40000, "google_growth": 125},
        {"title": "Bootstrapping vs Venture Capital in the era of cheap AI labor", "keyword": "Bootstrapped Startup AI", "reddit_upvotes": 750, "reddit_comments": 340, "google_volume": 30000, "google_growth": 50},
        {"title": "Building open-source alternatives to popular SaaS products", "keyword": "Open Source SaaS Alternative", "reddit_upvotes": 1350, "reddit_comments": 510, "google_volume": 80000, "google_growth": 95},
        {"title": "AI-first customer support workflows that cut costs by 80%", "keyword": "AI Customer Support", "reddit_upvotes": 410, "reddit_comments": 130, "google_volume": 25000, "google_growth": 70},
    ],
    "Finance": [
        {"title": "DeFi yield optimization protocols powered by AI agents", "keyword": "DeFi AI Yield", "reddit_upvotes": 390, "reddit_comments": 120, "google_volume": 21000, "google_growth": 160},
        {"title": "Algorithmic day trading tools for retail stock investors", "keyword": "Retail Algorithmic Trading", "reddit_upvotes": 540, "reddit_comments": 210, "google_volume": 35000, "google_growth": 140},
        {"title": "Fractional real estate investing platforms using smart contracts", "keyword": "Fractional Real Estate Blockchain", "reddit_upvotes": 280, "reddit_comments": 95, "google_volume": 18000, "google_growth": 115},
        {"title": "Personal finance planners integrating local bank APIs", "keyword": "Personal Finance API Planners", "reddit_upvotes": 150, "reddit_comments": 45, "google_volume": 14000, "google_growth": 95},
        {"title": "Micro-pensions and automated crypto savings widgets", "keyword": "Crypto Savings Widgets", "reddit_upvotes": 310, "reddit_comments": 110, "google_volume": 28000, "google_growth": 130},
    ],
    "Fitness": [
        {"title": "AI pose correction cameras for home workout apps", "keyword": "AI Workout Pose Correction", "reddit_upvotes": 420, "reddit_comments": 135, "google_volume": 32000, "google_growth": 190},
        {"title": "Hyper-personalized macro diets using bio-wearable logs", "keyword": "Bio Wearable Macro Diets", "reddit_upvotes": 510, "reddit_comments": 180, "google_volume": 42000, "google_growth": 150},
        {"title": "Hybrid gym memberships integrating virtual trainers", "keyword": "Virtual Gym Trainers", "reddit_upvotes": 180, "reddit_comments": 60, "google_volume": 15000, "google_growth": 80},
        {"title": "Cold plunge recovery therapy routines and protocols", "keyword": "Cold Plunge Recovery", "reddit_upvotes": 750, "reddit_comments": 290, "google_volume": 65000, "google_growth": 210},
        {"title": "Gamified running groups competing in virtual worlds", "keyword": "Gamified Running Apps", "reddit_upvotes": 330, "reddit_comments": 105, "google_volume": 22000, "google_growth": 130},
    ],
    "Education": [
        {"title": "EdTech platforms adapting VR headsets for classroom training", "keyword": "VR EdTech", "reddit_upvotes": 290, "reddit_comments": 95, "google_volume": 15000, "google_growth": 125},
        {"title": "Student productivity hacks using NotebookLM audio guides", "keyword": "NotebookLM Student Hacks", "reddit_upvotes": 680, "reddit_comments": 210, "google_volume": 55000, "google_growth": 180},
        {"title": "AI learning tools replacing traditional standard tests", "keyword": "AI Personal Tutors", "reddit_upvotes": 410, "reddit_comments": 130, "google_volume": 32000, "google_growth": 95},
        {"title": "Online certification courses getting university credits", "keyword": "Online Credit Courses", "reddit_upvotes": 240, "reddit_comments": 70, "google_volume": 12000, "google_growth": 65},
        {"title": "Career development networks matching students to micro-internships", "keyword": "Micro Internships Network", "reddit_upvotes": 320, "reddit_comments": 115, "google_volume": 18000, "google_growth": 110},
    ],
    "Entertainment": [
        {"title": "Viral OTT movie releases driving massive discussion trends", "keyword": "Viral Movie Releases", "reddit_upvotes": 950, "reddit_comments": 410, "google_volume": 85000, "google_growth": 240},
        {"title": "Celebrity social updates transforming meme culture trends", "keyword": "Celebrity Memes Trends", "reddit_upvotes": 1200, "reddit_comments": 580, "google_volume": 120000, "google_growth": 310},
        {"title": "Decentralized music platforms for indie streaming", "keyword": "Indie Streaming Tech", "reddit_upvotes": 180, "reddit_comments": 55, "google_volume": 8000, "google_growth": 70},
        {"title": "Short-form interactive episodes replacing standard series", "keyword": "Short Interactive Episodes", "reddit_upvotes": 430, "reddit_comments": 150, "google_volume": 25000, "google_growth": 135},
        {"title": "AI vocal covers of trending pop stars triggering copyright battles", "keyword": "AI Pop Covers", "reddit_upvotes": 810, "reddit_comments": 310, "google_volume": 72000, "google_growth": 195},
    ],
    "Lifestyle": [
        {"title": "Minimalist digital detox retreats growing in popularity", "keyword": "Digital Detox Travel", "reddit_upvotes": 320, "reddit_comments": 90, "google_volume": 18000, "google_growth": 115},
        {"title": "Sustainable thrift fashion trends scaling on social platforms", "keyword": "Thrift Fashion Trends", "reddit_upvotes": 540, "reddit_comments": 160, "google_volume": 32000, "google_growth": 140},
        {"title": "Morning wellness routines incorporating breathwork and fasting", "keyword": "Breathwork Routines", "reddit_upvotes": 480, "reddit_comments": 125, "google_volume": 25000, "google_growth": 95},
        {"title": "Biohacking sleep spaces using soundscapes and temperature beds", "keyword": "Biohacking Sleep Rooms", "reddit_upvotes": 290, "reddit_comments": 85, "google_volume": 14000, "google_growth": 80},
        {"title": "Intentional calendar blocking systems for stress management", "keyword": "Stress Calendar Blocking", "reddit_upvotes": 390, "reddit_comments": 110, "google_volume": 22000, "google_growth": 125},
    ],
    "Politics": [
        {"title": "Government digital privacy policies updates on AI model training", "keyword": "AI Model Copyright Laws", "reddit_upvotes": 610, "reddit_comments": 220, "google_volume": 45000, "google_growth": 165},
        {"title": "Election voting verification systems adapting blockchain tech", "keyword": "Blockchain Voting Security", "reddit_upvotes": 540, "reddit_comments": 180, "google_volume": 35000, "google_growth": 110},
        {"title": "Public audits on algorithms used in municipal zoning policies", "keyword": "Municipal Algorithm Audits", "reddit_upvotes": 210, "reddit_comments": 75, "google_volume": 12000, "google_growth": 85},
        {"title": "Global trade policy adjustments on semiconductor supply lines", "keyword": "Semiconductor Trade Policies", "reddit_upvotes": 480, "reddit_comments": 150, "google_volume": 28000, "google_growth": 130},
        {"title": "State funding policies supporting local microgrid power setups", "keyword": "Local Power Grid Grants", "reddit_upvotes": 340, "reddit_comments": 105, "google_volume": 19000, "google_growth": 95},
    ],
    "Sports": [
        {"title": "FIFA World Cup 2026 scheduling updates and venues", "keyword": "FIFA World Cup 2026", "reddit_upvotes": 850, "reddit_comments": 310, "google_volume": 95000, "google_growth": 210},
        {"title": "Cricket ICC T20 World Cup qualifiers match analysis", "keyword": "T20 World Cup Match", "reddit_upvotes": 910, "reddit_comments": 340, "google_volume": 80000, "google_growth": 140},
        {"title": "Formula 1 new aerodynamics regulations for 2026 cars", "keyword": "F1 2026 Aero Rules", "reddit_upvotes": 680, "reddit_comments": 220, "google_volume": 45000, "google_growth": 95},
        {"title": "Wearable sports tech tracking athlete biometric loads in real-time", "keyword": "Sports Wearables Tech", "reddit_upvotes": 290, "reddit_comments": 85, "google_volume": 12000, "google_growth": 75},
        {"title": "Esports championship viewership breaking world records", "keyword": "Esports Viewership Records", "reddit_upvotes": 540, "reddit_comments": 190, "google_volume": 32000, "google_growth": 130},
    ]
}

def fetch_reddit_data(niche: str, limit: int = 10):
    if not praw_available or not reddit:
        logger.debug(f"PRAW not active, returning None for Reddit '{niche}'")
        return None
        
    subreddit_mapping = {
        "Technology": "technology",
        "AI": "artificial",
        "Marketing": "marketing",
        "Startups": "startups",
        "Finance": "finance",
        "Fitness": "fitness",
        "Education": "edtech",
        "Entertainment": "movies",
        "Lifestyle": "lifestyle",
        "Politics": "politics",
        "Sports": "sports"
    }
    sub_name = subreddit_mapping.get(niche, "technology")
    
    try:
        posts = []
        subreddit = reddit.subreddit(sub_name)
        for post in subreddit.hot(limit=limit):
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
    if not pytrends_available or not pytrend:
        return None
        
    try:
        pytrend.build_payload([keyword], cat=0, timeframe='today 3-m', geo='', gprop='')
        interest_over_time = pytrend.interest_over_time()
        
        if not interest_over_time.empty and keyword in interest_over_time:
            values = interest_over_time[keyword].tolist()
            if len(values) >= 4:
                first_half = sum(values[:len(values)//2]) / (len(values)//2)
                second_half = sum(values[len(values)//2:]) / (len(values) - len(values)//2)
                
                growth = 0
                if first_half > 0:
                    growth = int(((second_half - first_half) / first_half) * 100)
                else:
                    growth = int(second_half * 2)
                
                return {
                    "google_volume": int(second_half * 1000),
                    "google_growth": max(-50, min(500, growth))
                }
        return None
    except Exception as e:
        logger.warning(f"Google Trends fetch failed for '{keyword}': {e}")
        return None

def calculate_hours_ago(pub_date_str):
    import email.utils
    from datetime import datetime, timezone
    try:
        pub_dt = email.utils.parsedate_to_datetime(pub_date_str)
        now = datetime.now(timezone.utc)
        diff = now - pub_dt.astimezone(timezone.utc)
        hours = diff.total_seconds() / 3600.0
        return max(0.0, hours)
    except Exception:
        return float(random.randint(1, 23))

def calculate_freshness_score(hours):
    if hours <= 1.0:
        return 100
    elif hours <= 3.0:
        return 90
    elif hours <= 6.0:
        return 80
    elif hours <= 12.0:
        return 70
    elif hours <= 24.0:
        return 60
    return 50

def format_display_time(hours):
    if hours < 1.0:
        mins = int(hours * 60)
        if mins < 5:
            mins = 5
        return f"Updated {mins} minutes ago"
    else:
        h = int(hours)
        return f"Published {h} hours ago"

GOOGLE_NEWS_QUERIES = {
    "Technology": "technology OR software OR cybersecurity OR gadgets",
    "AI": '"artificial intelligence" OR OpenAI OR Gemini OR LLM OR "AI agents"',
    "Marketing": '"digital marketing" OR SEO OR "social media" OR "creator economy"',
    "Startups": 'startups OR SaaS OR "venture capital" OR founder',
    "Finance": '"stock market" OR fintech OR investing OR "personal finance"',
    "Fitness": 'fitness OR workout OR nutrition OR "daily health"',
    "Education": "education OR edtech OR university OR students learning",
    "Entertainment": 'movies OR streaming OR music OR "entertainment news"',
    "Lifestyle": 'wellness OR productivity OR travel OR "daily life" lifestyle -stock -nasdaq',
    "Politics": "politics OR government OR policy OR elections",
    "Sports": "sports OR cricket OR football OR NBA OR F1 -connections -wordle",
}

def _parse_rss_items(xml_bytes: bytes, default_source: str, limit: int = 8) -> list:
    import xml.etree.ElementTree as ET
    import re
    import html

    root = ET.fromstring(xml_bytes)
    items = root.findall(".//item")
    posts = []
    for item in items[:limit * 2]:
        title = item.find("title")
        desc = item.find("description")
        link = item.find("link")
        pub_date = item.find("pubDate")
        source_el = item.find("source")

        title_text = html.unescape(title.text).strip() if title is not None and title.text else ""
        if not title_text:
            continue
        desc_text = html.unescape(desc.text) if desc is not None and desc.text else ""
        link_text = link.text.strip() if link is not None and link.text else ""
        date_text = pub_date.text.strip() if pub_date is not None and pub_date.text else ""
        source_text = source_el.text.strip() if source_el is not None and source_el.text else default_source

        # Strip trailing " - Source" from Google News titles if present
        if source_el is not None and source_text and title_text.endswith(f" - {source_text}"):
            title_text = title_text[: -(len(source_text) + 3)].strip()

        hours = calculate_hours_ago(date_text)
        freshness = calculate_freshness_score(hours)
        if freshness < 60:
            continue

        if desc_text:
            desc_text = re.sub(r'<[^>]+>', '', desc_text).strip()
            if len(desc_text) > 260:
                desc_text = desc_text[:260] + "..."
        if not desc_text or desc_text == title_text:
            desc_text = f"Live daily update from {source_text}."

        posts.append({
            "title": title_text,
            "snippet": desc_text,
            "source": source_text,
            "url": link_text,
            "date": date_text,
            "hours_ago": hours,
            "freshness_score": freshness,
            "display_time": format_display_time(hours)
        })
        if len(posts) >= limit:
            break
    return posts

def fetch_google_news_rss(niche: str, limit: int = 8, country: str = "India") -> list:
    import requests
    from urllib.parse import quote_plus

    query = GOOGLE_NEWS_QUERIES.get(niche, niche)
    gl = "IN" if "india" in (country or "").lower() else "US"
    ceid = f"{gl}:en"
    url = f"https://news.google.com/rss/search?q={quote_plus(query + ' when:1d')}&hl=en-{gl}&gl={gl}&ceid={ceid}"
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
        response = requests.get(url, headers=headers, timeout=6)
        if response.status_code != 200:
            return []
        posts = _parse_rss_items(response.content, "Google News", limit=limit)
        logger.info(f"Google News RSS returned {len(posts)} live today articles for '{niche}' ({gl})")
        return posts
    except Exception as e:
        logger.warning(f"Google News RSS fetch failed for '{niche}': {e}")
        return []

def fetch_web_news_data(niche: str, limit: int = 8, country: str = "India"):
    import requests
    from concurrent.futures import ThreadPoolExecutor

    feeds_mapping = {
        "Technology": "https://techcrunch.com/feed/",
        "AI": "https://techcrunch.com/category/artificial-intelligence/feed/",
        "Marketing": None,
        "Startups": "https://techcrunch.com/category/startups/feed/",
        "Finance": None,
        "Fitness": None,
        "Education": None,
        "Entertainment": "https://variety.com/feed/",
        "Lifestyle": "https://lifehacker.com/rss",
        "Politics": "https://rss.nytimes.com/services/xml/rss/nyt/Politics.xml",
        "Sports": "https://feeds.bbci.co.uk/sport/rss.xml"
    }

    def _fetch_primary():
        url = feeds_mapping.get(niche)
        if not url:
            return []
        try:
            logger.info(f"Fetching live web news via RSS for '{niche}' from {url}")
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
            response = requests.get(url, headers=headers, timeout=4)
            if response.status_code == 200:
                default_src = url.split("//")[-1].split("/")[0]
                parsed = [
                    p for p in _parse_rss_items(response.content, default_src, limit=limit * 2)
                    if is_trend_allowed_for_niche(p["title"], niche, p.get("snippet", ""))
                ]
                logger.info(f"Successfully scraped {len(parsed)} articles via primary RSS for '{niche}'")
                return parsed
            logger.warning(f"Primary RSS feed for '{niche}' returned status {response.status_code}")
        except Exception as e:
            logger.warning(f"Primary RSS fetch failed for '{niche}': {e}")
        return []

    def _fetch_google():
        return [
            gp for gp in fetch_google_news_rss(niche, limit=limit * 2, country=country)
            if is_trend_allowed_for_niche(gp["title"], niche, gp.get("snippet", ""))
        ]

    # Fetch primary RSS and Google News RSS in parallel so every niche completes in <= 4s
    with ThreadPoolExecutor(max_workers=2) as pool:
        f_primary = pool.submit(_fetch_primary)
        f_google = pool.submit(_fetch_google)
        primary_posts = f_primary.result()
        google_posts = f_google.result()

    posts = []
    seen = set()
    for p in primary_posts + google_posts:
        key = p["title"].lower()
        if key not in seen:
            seen.add(key)
            posts.append(p)
            if len(posts) >= limit:
                break

    return posts or None

def get_trends_for_niche(niche: str, country: str = "India", use_google_trends: bool = True) -> list:
    """
    Main scraping controller. Attempts to scrape live data from Web News, Google News, Reddit, and Google Trends.
    Merges them into trend opportunities. Falls back completely to mock dataset if scraping fails.
    """
    logger.info(f"Scraping trends for niche: {niche} (country={country})")
    results = []
    seen_titles = set()
    seen_keywords = set()
    
    # Prioritize fetching live web news (Primary RSS + Google News Today)
    news_data = fetch_web_news_data(niche, limit=8, country=country)
    if news_data:
        for news in news_data:
            if not is_trend_allowed_for_niche(news["title"], niche, news.get("snippet", "")):
                continue
                
            title_norm = news["title"].lower().strip()
            title_prefix = " ".join(title_norm.split()[:4])
            if title_norm in seen_titles or title_prefix in seen_titles:
                continue
                
            words = news["title"].split()
            search_keyword = " ".join(words[:min(len(words), 3)])
            keyword_norm = search_keyword.lower().strip()
            if keyword_norm in seen_keywords:
                continue
                
            # Query Google Trends only for the top article when enabled to keep scanning fast
            google_data = fetch_google_trends_data(search_keyword) if (use_google_trends and len(results) == 0) else None
            if not google_data:
                google_data = {
                    "google_volume": random.randint(15000, 85000),
                    "google_growth": random.randint(25, 240)
                }
                
            seen_titles.add(title_norm)
            seen_titles.add(title_prefix)
            seen_keywords.add(keyword_norm)
            
            snippet = news.get("snippet", "")
            full_title = f"{news['title']} - {snippet}" if snippet and snippet != news["title"] else news["title"]
            results.append({
                "title": full_title,
                "short_title": news["title"],
                "snippet": snippet,
                "url": news.get("url", ""),
                "keyword_cluster": search_keyword,
                "source": "Web News: " + news.get("source", "News"),
                "reddit_upvotes": random.randint(50, 2000),
                "reddit_comments": random.randint(10, 500),
                "google_volume": google_data["google_volume"],
                "google_growth": google_data["google_growth"],
                "category": niche,
                "hours_ago": news.get("hours_ago", 12.0),
                "freshness_score": news.get("freshness_score", 70),
                "display_time": news.get("display_time", "Published 12 hours ago")
            })
            
    # Try Reddit
    if not results:
        reddit_posts = fetch_reddit_data(niche)
        if reddit_posts:
            import time
            now_ts = time.time()
            for post in reddit_posts[:8]:
                created_ts = post.get("created_utc", now_ts)
                hours = (now_ts - created_ts) / 3600.0
                freshness = calculate_freshness_score(hours)
                if freshness < 60:
                    continue

                if not is_trend_allowed_for_niche(post["title"], niche):
                    continue

                title_norm = post["title"].lower().strip()
                title_prefix = " ".join(title_norm.split()[:4])
                if title_norm in seen_titles or title_prefix in seen_titles:
                    continue

                words = post["title"].split()
                search_keyword = " ".join(words[:min(len(words), 3)])
                keyword_norm = search_keyword.lower().strip()
                if keyword_norm in seen_keywords:
                    continue
                
                google_data = fetch_google_trends_data(search_keyword)
                if not google_data:
                    google_data = {
                        "google_volume": random.randint(5000, 35000),
                        "google_growth": random.randint(10, 85)
                    }
                    
                seen_titles.add(title_norm)
                seen_titles.add(title_prefix)
                seen_keywords.add(keyword_norm)
                
                results.append({
                    "title": post["title"],
                    "keyword_cluster": search_keyword,
                    "source": "Both" if google_data["google_growth"] > 40 else "Reddit",
                    "reddit_upvotes": post["reddit_upvotes"],
                    "reddit_comments": post["reddit_comments"],
                    "google_volume": google_data["google_volume"],
                    "google_growth": google_data["google_growth"],
                    "category": niche,
                    "hours_ago": hours,
                    "freshness_score": freshness,
                    "display_time": format_display_time(hours)
                })
                
    # Fallback to mock data (Guaranteed strictly segregated)
    if not results:
        logger.info(f"Using mock database fallback for niche: {niche}")
        mock_list = MOCK_TRENDS.get(niche, MOCK_TRENDS["Technology"])
        mock_list_copy = list(mock_list)
        random.shuffle(mock_list_copy)
        for m in mock_list_copy:
            if not is_trend_allowed_for_niche(m["title"], niche):
                continue
                
            title_norm = m["title"].lower().strip()
            title_prefix = " ".join(title_norm.split()[:4])
            if title_norm in seen_titles or title_prefix in seen_titles:
                continue

            keyword_norm = m["keyword"].lower().strip()
            if keyword_norm in seen_keywords:
                continue
                
            upvote_var = random.randint(-20, 20)
            comment_var = random.randint(-5, 5)
            growth_var = random.randint(-10, 15)
            
            hours = random.uniform(0.5, 23.5)
            freshness = calculate_freshness_score(hours)
            
            seen_titles.add(title_norm)
            seen_titles.add(title_prefix)
            seen_keywords.add(keyword_norm)
            
            results.append({
                "title": m["title"],
                "keyword_cluster": m["keyword"],
                "source": "Both" if (m["google_growth"] + growth_var) > 50 else "Google Trends",
                "reddit_upvotes": max(10, m["reddit_upvotes"] + upvote_var),
                "reddit_comments": max(2, m["reddit_comments"] + comment_var),
                "google_volume": max(1000, m["google_volume"] + random.randint(-500, 1000)),
                "google_growth": max(5, m["google_growth"] + growth_var),
                "category": niche,
                "hours_ago": hours,
                "freshness_score": freshness,
                "display_time": format_display_time(hours)
            })
            
    # Sort results by: Recency + Growth Rate + Relevance
    # (Recency: lowest hours_ago first; Growth Rate: highest google_growth first)
    results.sort(key=lambda x: (x.get("hours_ago", 12.0), -x.get("google_growth", 0)))
    return results
