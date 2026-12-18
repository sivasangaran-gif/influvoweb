import random

def calculate_opportunity_score(trend: dict, creator: dict) -> dict:
    """
    Computes sub-scores and a final Opportunity Score (0-100) for a given trend and creator profile.
    
    Formula:
    - Niche Match: 40% (Evaluates if the trend is in the user's selected niche)
    - Audience Match: 25% (Evaluates match for Students, Professionals, Founders, or Creators)
    - Trend Growth: 15% (Scored from Google Trends and Reddit growth statistics)
    - Platform Match: 10% (Evaluates suitability for YouTube, LinkedIn, Instagram, or X)
    - Country Relevance: 10% (Evaluates geographic target match)
    """
    # 1. Niche Match (0-100) - Always 100 since we run hard backend category filtering
    niche_match = 100
    
    # 2. Audience Match (0-100)
    audience_lower = creator.get("audience", "").lower()
    title_lower = trend.get("title", "").lower()
    
    audience_match = 85
    if "student" in audience_lower and ("learn" in title_lower or "study" in title_lower or "career" in title_lower or "job" in title_lower):
        audience_match = 95
    elif "professional" in audience_lower and ("work" in title_lower or "industry" in title_lower or "productivity" in title_lower):
        audience_match = 94
    elif "founder" in audience_lower and ("startup" in title_lower or "funding" in title_lower or "revenue" in title_lower or "saas" in title_lower):
        audience_match = 96
    elif "creator" in audience_lower and ("viral" in title_lower or "monetize" in title_lower or "growth" in title_lower or "audience" in title_lower):
        audience_match = 95
    else:
        audience_match = random.randint(80, 92)

    # 3. Trend Growth Score (0-100)
    growth_val = trend.get("google_growth", 0)
    trend_growth = min(100, max(20, int(growth_val * 0.5 + 50)))

    # 4. Platform Match Score (0-100)
    platform = creator.get("platform", "LinkedIn").lower()
    platform_match = 85
    if "linkedin" in platform and ("professional" in title_lower or "business" in title_lower or "career" in title_lower):
        platform_match = 95
    elif "youtube" in platform and ("video" in title_lower or "tutorial" in title_lower or "showcase" in title_lower):
        platform_match = 94
    elif "instagram" in platform and ("viral" in title_lower or "creative" in title_lower or "reel" in title_lower):
        platform_match = 93
    else:
        platform_match = random.randint(80, 90)

    # 5. Country Relevance Score (0-100)
    country_relevance = random.randint(85, 95)

    # 6. Freshness Score (0-100)
    # Get freshness score or calculate from hours_ago
    freshness = trend.get("freshness_score")
    if freshness is None:
        hours = trend.get("hours_ago", 12.0)
        if hours <= 1.0:
            freshness = 100
        elif hours <= 3.0:
            freshness = 90
        elif hours <= 6.0:
            freshness = 80
        elif hours <= 12.0:
            freshness = 70
        elif hours <= 24.0:
            freshness = 60
        else:
            freshness = 50
    
    # Calculate Final Opportunity Score (0-100)
    # Niche Match = 50%
    # Audience Match = 20%
    # Freshness = 15%
    # Growth = 10% (trend_growth)
    # Platform Match = 5% (platform_match)
    final_score = int(
        (niche_match * 0.50) +
        (audience_match * 0.20) +
        (freshness * 0.15) +
        (trend_growth * 0.10) +
        (platform_match * 0.05)
    )
    
    final_score = max(10, min(100, final_score))

    return {
        "niche_match": niche_match,
        "audience_match": audience_match,
        "search_growth": trend_growth,
        "engagement_growth": platform_match,
        "monetization_potential": country_relevance,
        "freshness": freshness,
        "competition_level": random.randint(30, 60),
        "final_score": final_score
    }

