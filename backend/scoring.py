import random

def calculate_opportunity_score(trend: dict, creator: dict) -> dict:
    """
    Computes sub-scores and a final Opportunity Score (0-100) for a given trend and creator profile.
    
    Formula:
    - Audience Match: Evaluates if the trend content matches the creator's target audience.
    - Search Growth Score: Normalized score based on Google Trends growth percentage.
    - Engagement Score: Normalized score based on Reddit upvotes and comments.
    - Monetization Potential: Based on niche commercial intent (Startups/Marketing higher than general Tech).
    - Competition Level: Derived from Google Search Volume (more volume = more competition).
    - Final Score: Weighted sum of positive indicators, penalized slightly by high competition.
    """
    
    # 1. Audience Match (0-100)
    # Give a boost if keywords in the trend title match the creator's audience
    audience_lower = creator.get("audience", "").lower()
    title_lower = trend.get("title", "").lower()
    
    audience_match = 85 # Default base match
    if "student" in audience_lower and "student" in title_lower:
        audience_match = 95
    elif "professional" in audience_lower and ("career" in title_lower or "work" in title_lower or "tool" in title_lower):
        audience_match = 94
    elif "founder" in audience_lower and ("startup" in title_lower or "saas" in title_lower or "mrr" in title_lower):
        audience_match = 96
    else:
        # Subtle random factor for variety in demo
        audience_match = random.randint(80, 92)

    # 2. Search Growth Score (0-100)
    growth_val = trend.get("google_growth", 0)
    if growth_val >= 200:
        search_growth = 98
    elif growth_val >= 100:
        search_growth = 92
    elif growth_val >= 50:
        search_growth = 85
    elif growth_val >= 0:
        search_growth = 60 + int(growth_val * 0.5)
    else:
        search_growth = max(10, 60 + growth_val)

    # 3. Engagement Score (0-100)
    upvotes = trend.get("reddit_upvotes", 0)
    comments = trend.get("reddit_comments", 0)
    raw_engagement = upvotes + (comments * 2.5)
    if raw_engagement >= 1000:
        engagement_growth = 95
    elif raw_engagement >= 500:
        engagement_growth = 88
    elif raw_engagement >= 100:
        engagement_growth = 75
    else:
        engagement_growth = max(30, int(30 + raw_engagement * 0.4))

    # 4. Monetization Potential (0-100)
    niche = creator.get("niche", "Technology")
    if niche == "Startups":
        monetization_potential = random.randint(90, 97) # High B2B SaaS value
    elif niche == "Marketing":
        monetization_potential = random.randint(88, 95) # High lead generation value
    elif niche == "AI":
        monetization_potential = random.randint(85, 93) # High tool sponsorship value
    else:
        monetization_potential = random.randint(78, 88)

    # 5. Competition Level (0-100)
    # High search volume indicates higher competition
    volume = trend.get("google_volume", 10000)
    if volume >= 80000:
        competition_level = random.randint(65, 80)
    elif volume >= 30000:
        competition_level = random.randint(50, 65)
    else:
        competition_level = random.randint(30, 50)

    # Calculate Final Opportunity Score (0-100)
    # We want a high score to represent high opportunity:
    # High match, high growth, high engagement, high monetization, but lower competition.
    # Score weight:
    # 30% Audience Match
    # 25% Search Growth
    # 20% Engagement
    # 15% Monetization
    # 10% Inverse of competition (i.e. (100 - Competition) * 0.1)
    
    inverse_competition = 100 - competition_level
    
    final_score = int(
        (audience_match * 0.30) +
        (search_growth * 0.25) +
        (engagement_growth * 0.20) +
        (monetization_potential * 0.15) +
        (inverse_competition * 0.10)
    )
    
    # Cap final score between 0 and 100
    final_score = max(10, min(99, final_score))

    return {
        "audience_match": audience_match,
        "search_growth": search_growth,
        "engagement_growth": engagement_growth,
        "monetization_potential": monetization_potential,
        "competition_level": competition_level,
        "final_score": final_score
    }
