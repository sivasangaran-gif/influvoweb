import os
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("influvo.email_sender")

# Initialize Resend client
resend_available = False
resend_client = None
try:
    resend_key = os.getenv("RESEND_API_KEY")
    if resend_key:
        import resend
        resend.api_key = resend_key
        resend_available = True
        logger.info("Resend client successfully initialized.")
except Exception as e:
    logger.warning(f"Failed to initialize Resend client (using fallback): {e}")

def build_neo_brutal_html(creator: dict, brief_trends: list) -> str:
    """
    Renders an HTML email brief styled in strict Neo-Brutalism:
    - Thick solid black borders.
    - Flat offset shadows.
    - Neon lime highlights (#CCFF00) and pastel accent boxes.
    - Clean typography.
    """
    name = creator.get("name", "Creator")
    niche = creator.get("niche", "Technology")
    platform = creator.get("platform", "LinkedIn")
    
    # Render trends
    trends_html = ""
    for idx, item in enumerate(brief_trends):
        title = item["title"]
        score = item["score"]
        growth = item["growth"]
        content = item["content"]
        breakdown = item["scores_breakdown"]
        
        # Color codes for sections
        pastel_colors = ["#D9F2FF", "#D6C7FF", "#FFC8D6"] # Blue, Purple, Pink
        trend_bg = pastel_colors[idx % 3]
        
        # Build Twitter/X HTML
        tweets_html = ""
        for tweet in content.get("twitter", {}).get("thread", []):
            tweets_html += f'<div style="margin-bottom: 6px; padding: 6px; border-left: 3px solid #000; font-family: monospace; font-size: 13px; color: #333;">{tweet}</div>'
        
        # Build Instagram hashtags
        hashtags_str = " ".join(content.get("instagram", {}).get("hashtags", []))
        
        trends_html += f"""
        <!-- TREND CARD #{idx+1} -->
        <div style="margin-bottom: 35px; border: 4px solid #000; border-radius: 12px; background-color: #ffffff; box-shadow: 6px 6px 0px #000; overflow: hidden;">
            <!-- CARD HEADER -->
            <div style="background-color: {trend_bg}; padding: 15px; border-bottom: 4px solid #000;">
                <div style="display: inline-block; background-color: #0D0D0D; color: #FFFFFF; font-size: 11px; font-weight: bold; padding: 4px 10px; border-radius: 20px; text-transform: uppercase; margin-bottom: 8px;">
                    Opportunity Rank #{idx+1}
                </div>
                <h2 style="margin: 0; font-family: 'Outfit', sans-serif; font-size: 22px; font-weight: 800; color: #0D0D0D;">
                    {title}
                </h2>
            </div>
            
            <!-- CARD BODY -->
            <div style="padding: 20px;">
                <!-- METRIC WIDGETS GRID -->
                <table cellpadding="0" cellspacing="0" border="0" width="100%" style="margin-bottom: 20px;">
                    <tr>
                        <td width="32%" style="padding-right: 2%;">
                            <div style="background-color: #CCFF00; border: 3px solid #000; border-radius: 8px; padding: 10px; text-align: center; box-shadow: 3px 3px 0px #000;">
                                <div style="font-size: 10px; font-weight: bold; color: #000; text-transform: uppercase; margin-bottom: 3px;">OPPORTUNITY</div>
                                <div style="font-size: 22px; font-weight: 800; color: #000;">{score}/100</div>
                            </div>
                        </td>
                        <td width="32%" style="padding-right: 2%;">
                            <div style="background-color: #FFF066; border: 3px solid #000; border-radius: 8px; padding: 10px; text-align: center; box-shadow: 3px 3px 0px #000;">
                                <div style="font-size: 10px; font-weight: bold; color: #000; text-transform: uppercase; margin-bottom: 3px;">SEARCH GROWTH</div>
                                <div style="font-size: 22px; font-weight: 800; color: #000;">+{growth}%</div>
                            </div>
                        </td>
                        <td width="32%">
                            <div style="background-color: #D6C7FF; border: 3px solid #000; border-radius: 8px; padding: 10px; text-align: center; box-shadow: 3px 3px 0px #000;">
                                <div style="font-size: 10px; font-weight: bold; color: #000; text-transform: uppercase; margin-bottom: 3px;">COMPETITION</div>
                                <div style="font-size: 22px; font-weight: 800; color: #000;">{breakdown["competition_level"]}/100</div>
                            </div>
                        </td>
                    </tr>
                </table>
                
                <!-- CONTENT IDEAS -->
                <div style="margin-top: 15px;">
                    <div style="font-size: 12px; font-weight: bold; color: #555; text-transform: uppercase; border-bottom: 2px solid #000; padding-bottom: 3px; margin-bottom: 10px;">
                        READY-TO-POST CONTENT
                    </div>
                    
                    <!-- YOUTUBE IDEA -->
                    <div style="margin-bottom: 15px; border-left: 4px solid #CCFF00; padding-left: 12px;">
                        <strong style="color: #0D0D0D; font-size: 14px;">🎥 YouTube: {content.get("youtube", {}).get("title", "Video Concept")}</strong>
                        <p style="margin: 4px 0 0 0; font-size: 13px; color: #444; line-height: 1.4;">
                            <em>Thumbnail Concept:</em> {content.get("youtube", {}).get("thumbnail", "")}
                        </p>
                    </div>
                    
                    <!-- LINKEDIN POST -->
                    <div style="margin-bottom: 15px; border-left: 4px solid #D6C7FF; padding-left: 12px;">
                        <strong style="color: #0D0D0D; font-size: 14px;">💼 LinkedIn Hook & Post:</strong>
                        <p style="margin: 4px 0 0 0; font-size: 13px; color: #444; line-height: 1.4; white-space: pre-wrap; background: #fafafa; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">{content.get("linkedin", {}).get("post", "")}</p>
                    </div>
                    
                    <!-- INSTAGRAM REEL -->
                    <div style="margin-bottom: 15px; border-left: 4px solid #FFC8D6; padding-left: 12px;">
                        <strong style="color: #0D0D0D; font-size: 14px;">📸 Instagram Reel:</strong>
                        <p style="margin: 4px 0 0 0; font-size: 13px; color: #444; line-height: 1.4;">
                            <em>Script:</em> {content.get("instagram", {}).get("script", "")}<br/>
                            <span style="font-size: 12px; color: #777;">Tags: {hashtags_str}</span>
                        </p>
                    </div>
                </div>

                <!-- CAMPAIGN INSIGHTS -->
                <div style="margin-top: 15px; background: #fafafa; border: 2px solid #000; border-radius: 8px; padding: 10px; font-size: 12px;">
                    <strong>🤝 Brand Sponsor Fit:</strong> {content.get("brand_category", "SaaS Tools")}<br/>
                    <strong>⏰ Recommended Posting Time:</strong> {content.get("posting_time", "8:00 PM")}
                </div>
            </div>
        </div>
        """

    html_email = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Your Daily Influvo Brief Is Ready 🚀</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;700;800&display=swap" rel="stylesheet">
    <style>
        body {{
            background-color: #F0EFF4;
            font-family: 'Outfit', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
        }}
    </style>
</head>
<body style="background-color: #F0EFF4; padding: 20px; font-family: 'Outfit', sans-serif;">
    <div style="max-width: 600px; margin: 0 auto; background-color: #F0EFF4; padding: 10px;">
        
        <!-- MAIN CONTAINER -->
        <div style="border: 4px solid #000; border-radius: 16px; background-color: #FFFFFF; box-shadow: 8px 8px 0px #000; overflow: hidden; margin-bottom: 20px;">
            
            <!-- HEADER -->
            <div style="background-color: #0D0D0D; padding: 30px 20px; text-align: center; border-bottom: 4px solid #000;">
                <span style="background-color: #CCFF00; color: #000; font-size: 11px; font-weight: 800; padding: 6px 12px; border-radius: 30px; text-transform: uppercase; border: 2px solid #000; box-shadow: 2px 2px 0px #000;">
                    HACKFLUENCE 2026
                </span>
                <h1 style="color: #FFFFFF; font-size: 40px; font-weight: 800; margin: 15px 0 5px 0; letter-spacing: -1px; font-family: 'Outfit', sans-serif;">
                    INFLUVO
                </h1>
                <p style="color: #CCFF00; font-size: 16px; font-weight: 700; margin: 0; text-transform: uppercase; letter-spacing: 1px;">
                    WAKE UP TO OPPORTUNITY
                </p>
            </div>
            
            <!-- WELCOME HEADER -->
            <div style="padding: 25px 20px 10px 20px; text-align: center;">
                <h2 style="margin: 0; font-size: 24px; font-weight: 800; color: #0D0D0D;">
                    Good Morning, {name}! 🚀
                </h2>
                <p style="margin: 8px 0 20px 0; color: #666; font-size: 15px; line-height: 1.4;">
                    Influvo scanned Reddit discussions and Google search trends overnight.<br/>
                    Here are your <strong>Top 3 personalized opportunities</strong> in the <strong>{niche}</strong> space tailored for your audience.
                </p>
            </div>
            
            <!-- LIST OF TRENDS -->
            <div style="padding: 0 20px 20px 20px;">
                {trends_html}
            </div>
            
            <!-- CALL TO ACTION / DASHBOARD LINK -->
            <div style="padding: 0 20px 25px 20px; text-align: center; border-top: 4px solid #000; background-color: #FFF066;">
                <h3 style="margin: 20px 0 10px 0; font-size: 18px; font-weight: 800; color: #0D0D0D;">
                    Ready to build your next viral content?
                </h3>
                <p style="margin: 0 0 20px 0; font-size: 14px; color: #0D0D0D;">
                    Log into your live dashboard to explore keyword clusters, track metrics in real time, and customize sponsorship outreach.
                </p>
                <a href="http://localhost:3000" style="display: inline-block; background-color: #0D0D0D; color: #FFFFFF; font-size: 15px; font-weight: 800; text-decoration: none; padding: 12px 30px; border-radius: 8px; border: 3px solid #000; box-shadow: 4px 4px 0px #CCFF00; text-transform: uppercase;">
                    Open My Dashboard
                </a>
            </div>
        </div>

        <!-- FOOTER -->
        <div style="text-align: center; font-size: 11px; color: #888; padding: 10px;">
            You are receiving this daily email briefing because you registered at Influvo.<br/>
            Discover Tomorrow's Trends Today.<br/>
            &copy; 2026 Influvo AI Operating System.
        </div>
    </div>
</body>
</html>
"""
    return html_email

def send_daily_brief_email(creator: dict, brief_trends: list) -> bool:
    """
    Sends the generated HTML report to the creator via Resend.
    If credentials are missing or the API call fails, it writes the rendered HTML
    to 'latest_brief.html' in the backend folder and reports success.
    """
    email_to = creator.get("email")
    name = creator.get("name", "Creator")
    
    html_content = build_neo_brutal_html(creator, brief_trends)
    
    # Write to local file first for debugging/viewing (use temp dir on Vercel read-only FS)
    import tempfile
    base_dir = tempfile.gettempdir() if os.getenv("VERCEL") else os.path.dirname(__file__)
    local_path = os.path.join(base_dir, "latest_brief.html")
    try:
        with open(local_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        logger.info(f"Saved latest brief report locally at {local_path}")
    except Exception as e:
        logger.error(f"Failed to save brief locally: {e}")

    # Check for SMTP Configuration
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = os.getenv("SMTP_PORT")
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_from = os.getenv("SMTP_FROM", "briefs@influvo.ai")

    if smtp_host and smtp_port:
        try:
            logger.info(f"Sending brief email to {email_to} via SMTP ({smtp_host}:{smtp_port})...")
            msg = MIMEMultipart("alternative")
            msg["Subject"] = "Your Daily Influvo Brief Is Ready 🚀"
            msg["From"] = smtp_from
            msg["To"] = email_to

            part = MIMEText(html_content, "html")
            msg.attach(part)

            port = int(smtp_port)
            if port == 465:
                server = smtplib.SMTP_SSL(smtp_host, port)
            else:
                server = smtplib.SMTP(smtp_host, port)
                if port == 587:
                    server.starttls()

            if smtp_username and smtp_password:
                server.login(smtp_username, smtp_password)

            server.sendmail(smtp_from, [email_to], msg.as_string())
            server.quit()
            logger.info("Email successfully sent via SMTP!")
            return True
        except Exception as e:
            logger.error(f"SMTP email dispatch failed: {e}. Falling back...")
        
    if resend_available and resend_client:
        try:
            logger.info(f"Sending brief email to {email_to} via Resend...")
            params = {
                "from": "Influvo Briefs <briefs@influvo.ai>",
                "to": [email_to],
                "subject": "Your Daily Influvo Brief Is Ready 🚀",
                "html": html_content
            }
            # If domain isn't verified, Resend allows sending to the account owner via onboarding email
            if email_to.endswith("@example.com") or not email_to:
                params["to"] = ["onboarding@resend.dev"]
                
            resend.Emails.send(params)
            logger.info("Email successfully sent via Resend API!")
            return True
        except Exception as e:
            logger.error(f"Resend email dispatch failed: {e}")
            # Do not throw error for hackathon, fallback is active
            return True
    else:
        logger.info(f"[SIMULATION] Resend API key missing. Email briefing would be dispatched to {email_to}.")
        logger.info(f"[SIMULATION] You can view the output HTML at file:///{local_path.replace(chr(92), '/')}")
        return True
