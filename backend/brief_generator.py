import os
import json
import logging
import random
from openai import OpenAI
from dotenv import load_dotenv
from scoring import calculate_opportunity_score

load_dotenv()
logger = logging.getLogger("influvo.brief_generator")

# Initialize OpenAI Client if key is available
openai_client = None
openai_available = False
try:
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        openai_client = OpenAI(api_key=api_key)
        openai_available = True
        logger.info("OpenAI client successfully initialized.")
except Exception as e:
    logger.warning(f"Failed to initialize OpenAI client (using fallback): {e}")

def generate_ai_content_real(trend_title: str, creator: dict) -> dict:
    """Calls OpenAI API to generate highly tailored content copy."""
    name = creator.get("name", "Creator")
    niche = creator.get("niche", "Technology")
    platform = creator.get("platform", "LinkedIn")
    audience = creator.get("audience", "Students")
    country = creator.get("country", "India")
    
    prompt = f"""
    You are an expert AI content strategist for creators. 
    Generate highly engaging, ready-to-post content for a creator named {name} who is in the "{niche}" niche, targeting "{audience}" in "{country}".
    The trend they are capitalizing on is: "{trend_title}".
    
    Generate content for the following formats:
    1. YouTube: Video Title, Video Concept, and Thumbnail Concept.
    2. Instagram/Reel: Reel Concept, Script, Caption, and Hashtags.
    3. LinkedIn: A professional, insightful text-only post (hook, body, call-to-action).
    4. X (Twitter): A compelling 3-tweet thread hook and structure.
    5. Brand Fit: Recommended brand categories to approach for sponsorships.
    6. Best Posting Time: Choose a specific high-engagement hour (e.g. 7 PM or 8 AM) based on the target audience.
    
    Return the response ONLY as a valid JSON object with the following keys (do not include markdown wrapping or backticks, just raw JSON):
    {{
      "youtube": {{
        "title": "...",
        "concept": "...",
        "thumbnail": "..."
      }},
      "instagram": {{
        "concept": "...",
        "script": "...",
        "caption": "...",
        "hashtags": ["...", "..."]
      }},
      "linkedin": {{
        "post": "..."
      }},
      "twitter": {{
        "thread": ["tweet 1...", "tweet 2...", "tweet 3..."]
      }},
      "brand_category": "...",
      "posting_time": "..."
    }}
    """
    
    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini", # standard efficient model
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        logger.error(f"OpenAI content generation failed: {e}")
        return generate_ai_content_mock(trend_title, creator)

def generate_ai_content_mock(trend_title: str, creator: dict) -> dict:
    """Generates a high-quality mockup of AI content based on templates to avoid API costs or key errors."""
    name = creator.get("name", "Creator")
    niche = creator.get("niche", "Technology")
    audience = creator.get("audience", "Students")
    
    # Custom templates matching the trend title
    clean_title = trend_title.replace("OpenAI", "").replace("AI", "").strip()
    
    # Generic templates
    yt_title = f"How {clean_title} Is Changing Everything For {audience}!"
    yt_concept = f"A deep dive video showing the practical utility of {trend_title} specifically designed for {audience}. We will compare manual methods with this new trend and show a 10x workflow speed-up."
    yt_thumb = f"A split screen showing a stressed student/professional on the left with a red cross, and an automated AI avatar on the right with a green checkmark and a neon growth graphic. Big text: '10x FASTER!' in neon lime."
    
    ig_concept = f"Show a quick 15-second screen recording demonstrating {trend_title} in action, starting with a bold text hook."
    ig_script = f"[0:00 - 0:03] (Hook - text on screen: 'Stop doing this manually!')\n" \
                f"Hey guys! If you are still doing this the old way, you are falling behind.\n" \
                f"[0:03 - 0:10] (Show screen walkthrough of {trend_title})\n" \
                f"Look at how easily this handles the heavy lifting in seconds.\n" \
                f"[0:10 - 0:15] (Call to Action)\n" \
                f"Drop a comment with '{niche.upper()}' and I'll send you my secret template!"
                
    ig_caption = f"🚀 This new trend ({trend_title}) is a game changer for {audience}. Say goodbye to hours of wasted time and hello to productivity. Which feature are you trying first?"
    ig_tags = [f"#{niche.lower()}", "#productivity", "#aitools", "#creatoreconomy", f"#{audience.lower()}"]
    
    li_post = f"If you're in the {niche} space, you cannot ignore this trend:\n\n" \
              f"👉 {trend_title}\n\n" \
              f"I've spent the last few days analyzing this shift, and here are the 3 major takeaways you need to know:\n\n" \
              f"1️⃣ Workflow efficiency will skyrocket. Early adopters are already seeing a 10x output boost.\n" \
              f"2️⃣ Access is democratized. You don't need a massive budget or team to leverage this.\n" \
              f"3️⃣ The skill gap is narrowing. Focus on orchestration rather than basic execution.\n\n" \
              f"What are your thoughts? Is this a flash in the pan, or is it here to stay?\n\n" \
              f"#leadership #innovation #{niche.lower()}"
              
    tw_thread = [
        f"1/ A massive shift is happening right now in {niche} with {trend_title}. If you're a {audience}, here is why you should care. 👇 Thread",
        f"2/ Traditionally, this required complex setups. Now, simple prompt-based orchestrations let you automate the entire pipeline overnight. It's saving creators up to 15 hours a week.",
        f"3/ Want to get started? Check my bio for a step-by-step cheatsheet or comment below and I'll DM it to you!"
    ]
    
    brand_cat_choices = {
        "Technology": "Productivity Apps, Developer Tools, Gadget Brands",
        "AI": "AI Tool suites, Notion Templates, Cloud Compute Providers",
        "Marketing": "Email marketing services, Social schedulers, Lead-gen platforms",
        "Startups": "No-code platforms, Hosting services, Fintech cards"
    }
    
    brand_cat = brand_cat_choices.get(niche, "SaaS platforms, E-learning courses")
    posting_time = random.choice(["8:00 AM", "12:30 PM", "7:30 PM", "9:00 PM"])

    return {
        "youtube": {
            "title": yt_title,
            "concept": yt_concept,
            "thumbnail": yt_thumb
        },
        "instagram": {
            "concept": ig_concept,
            "script": ig_script,
            "caption": ig_caption,
            "hashtags": ig_tags
        },
        "linkedin": {
            "post": li_post
        },
        "twitter": {
            "thread": tw_thread
        },
        "brand_category": brand_cat,
        "posting_time": posting_time
    }

def generate_personalized_brief(creator: dict, trends_list: list) -> dict:
    """
    Ranks trends by Opportunity Score, selects the top 3, and generates AI content for them.
    """
    scored_trends = []
    
    for trend in trends_list:
        scores = calculate_opportunity_score(trend, creator)
        scored_trends.append({
            "trend_data": trend,
            "scores": scores
        })
        
    # Sort trends descending by final opportunity score
    scored_trends.sort(key=lambda x: x["scores"]["final_score"], reverse=True)
    
    # Select top 3
    top_3 = scored_trends[:3]
    
    # Generate content for each of the top 3
    brief_trends = []
    for idx, item in enumerate(top_3):
        trend_title = item["trend_data"]["title"]
        logger.info(f"Generating content for Trend #{idx+1}: {trend_title}")
        
        # Determine whether to call real OpenAI API
        if openai_available:
            content = generate_ai_content_real(trend_title, creator)
        else:
            content = generate_ai_content_mock(trend_title, creator)
            
        brief_trends.append({
            "trend_id": item["trend_data"].get("id", f"trend_{idx}"),
            "title": trend_title,
            "score": item["scores"]["final_score"],
            "growth": item["trend_data"]["google_growth"],
            "details": item["trend_data"],
            "scores_breakdown": item["scores"],
            "content": content
        })
        
    return {
        "creator_id": creator.get("id"),
        "brief_trends": brief_trends
    }
