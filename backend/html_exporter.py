import os
import html
import logging
from datetime import datetime

logger = logging.getLogger("influvo.html_exporter")

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NICHES_DIR = os.path.join(WORKSPACE_ROOT, "niches")

NICHE_COLORS = {
    "Technology": "#D9F2FF",
    "AI": "#D6C7FF",
    "Marketing": "#FFC8D6",
    "Startups": "#FFE0B2",
    "Finance": "#C8E6C9",
    "Fitness": "#FFCDD2",
    "Education": "#E0F7FA",
    "Entertainment": "#FFF9C4",
    "Lifestyle": "#E0F2F1",
    "Politics": "#C5CAE9",
    "Sports": "#E2F0D9",
}

ALL_NICHES = list(NICHE_COLORS.keys())


def niche_slug(niche: str) -> str:
    return niche.strip().lower().replace(" ", "-")


def _esc(val: object) -> str:
    return html.escape(str(val or ""), quote=True)


def write_niche_index_html(
    niche: str,
    articles: list,
    brief_trends: list | None = None,
    date_str: str | None = None,
) -> str:
    """Writes a standalone index.html file for a single niche under <workspace>/niches/<slug>/index.html."""
    if os.getenv("VERCEL"):
        return ""
    slug = niche_slug(niche)
    out_dir = os.path.join(NICHES_DIR, slug)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "index.html")

    bg_color = NICHE_COLORS.get(niche, "#D9F2FF")
    today = date_str or datetime.utcnow().date().isoformat()
    updated_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    nav_pills = "".join(
        f'<a href="../{niche_slug(n)}/index.html" '
        f'style="display:inline-block;padding:6px 12px;border:2px solid #000;border-radius:8px;'
        f'font-size:11px;font-weight:900;text-transform:uppercase;text-decoration:none;color:#000;'
        f'background:{"#CCFF00" if n == niche else "#fff"};">{_esc(n)}</a>'
        for n in ALL_NICHES
    )

    articles_html = ""
    if articles:
        for art in articles:
            title = _esc(art.get("title", ""))
            snippet = _esc(art.get("snippet", ""))
            source = _esc(art.get("source", "Live News"))
            display_time = _esc(art.get("display_time", "Updated today"))
            url = _esc(art.get("url", ""))
            link_btn = (
                f'<a href="{url}" target="_blank" rel="noopener noreferrer" '
                f'style="display:inline-block;background:#CCFF00;border:2px solid #000;padding:5px 10px;'
                f'border-radius:6px;font-size:11px;font-weight:900;text-decoration:none;color:#000;">'
                f'READ ARTICLE ↗</a>'
                if url
                else ""
            )
            articles_html += f"""
            <article style="background:#fff;border:3px solid #000;border-radius:12px;padding:16px;box-shadow:4px 4px 0 #000;">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap;">
                <span style="background:{bg_color};border:2px solid #000;padding:3px 8px;border-radius:6px;font-size:10px;font-weight:900;text-transform:uppercase;">{source}</span>
                <span style="font-size:11px;font-weight:700;color:#444;">{display_time}</span>
              </div>
              <h3 style="margin:0 0 8px 0;font-size:17px;font-weight:900;line-height:1.3;">{title}</h3>
              <p style="margin:0 0 12px 0;font-size:13px;color:#333;line-height:1.45;">{snippet}</p>
              {link_btn}
            </article>
            """
    else:
        articles_html = '<p style="font-weight:700;">No articles fetched yet for this niche.</p>'

    briefs_html = ""
    if brief_trends:
        cards = ""
        for idx, item in enumerate(brief_trends):
            content = item.get("content", {}) or {}
            t_title = _esc(item.get("title", ""))
            score = _esc(item.get("score", 90))
            growth = _esc(item.get("growth", 100))
            yt_title = _esc((content.get("youtube") or {}).get("title", ""))
            li_post = _esc((content.get("linkedin") or {}).get("post", ""))
            cards += f"""
            <div style="background:#fff;border:3px solid #000;border-radius:12px;padding:16px;box-shadow:4px 4px 0 #000;margin-bottom:14px;">
              <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
                <span style="background:#000;color:#CCFF00;padding:3px 8px;border-radius:6px;font-size:10px;font-weight:900;">TREND #{idx+1}</span>
                <span style="background:#CCFF00;border:2px solid #000;padding:2px 8px;border-radius:6px;font-size:10px;font-weight:900;">SCORE {score}/100</span>
                <span style="background:#FFF066;border:2px solid #000;padding:2px 8px;border-radius:6px;font-size:10px;font-weight:900;">+{growth}% GROWTH</span>
              </div>
              <h3 style="margin:0 0 8px 0;font-size:16px;font-weight:900;">{t_title}</h3>
              <p style="margin:0 0 6px 0;font-size:12px;"><strong>YouTube Idea:</strong> {yt_title}</p>
              <p style="margin:0;font-size:12px;white-space:pre-line;background:#fafafa;border:1px solid #ddd;padding:8px;border-radius:6px;"><strong>LinkedIn Draft:</strong>\n{li_post}</p>
            </div>
            """
        briefs_html = f"""
        <section style="margin-top:28px;">
          <h2 style="font-size:18px;font-weight:900;text-transform:uppercase;border-bottom:3px solid #000;padding-bottom:6px;">AI Content Briefs ({_esc(niche)})</h2>
          {cards}
        </section>
        """

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>INFLUVO Daily News — {_esc(niche)} ({today})</title>
</head>
<body style="margin:0;padding:24px;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#FCFCFD;color:#0D0D0D;">
  <div style="max-width:980px;margin:0 auto;">
    <header style="background:{bg_color};border:4px solid #000;border-radius:16px;padding:20px;box-shadow:6px 6px 0 #000;margin-bottom:20px;">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
        <div>
          <span style="background:#000;color:#CCFF00;padding:4px 10px;border-radius:20px;font-size:11px;font-weight:900;text-transform:uppercase;">INFLUVO LIVE NEWS • {today}</span>
          <h1 style="margin:10px 0 4px 0;font-size:32px;font-weight:900;text-transform:uppercase;">{_esc(niche)} Daily Updates</h1>
          <p style="margin:0;font-size:12px;font-weight:700;">Updated: {updated_str} • {len(articles)} live articles stored offline</p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <a href="../../index.html" style="background:#fff;border:3px solid #000;padding:8px 14px;border-radius:10px;font-size:12px;font-weight:900;text-decoration:none;color:#000;box-shadow:3px 3px 0 #000;">← ALL NICHES</a>
          <a href="http://localhost:3000/dashboard" style="background:#CCFF00;border:3px solid #000;padding:8px 14px;border-radius:10px;font-size:12px;font-weight:900;text-decoration:none;color:#000;box-shadow:3px 3px 0 #000;">LIVE DASHBOARD ↗</a>
        </div>
      </div>
      <nav style="display:flex;flex-wrap:wrap;gap:6px;margin-top:16px;">
        {nav_pills}
      </nav>
    </header>

    <section>
      <h2 style="font-size:18px;font-weight:900;text-transform:uppercase;border-bottom:3px solid #000;padding-bottom:6px;">Today's Headlines</h2>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px;margin-top:14px;">
        {articles_html}
      </div>
    </section>

    {briefs_html}
  </div>
</body>
</html>
"""
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page_html)
    return out_path


def write_master_index_html(by_niche: dict, date_str: str | None = None) -> str:
    """Writes the root workspace index.html linking to all separate niche index.html pages."""
    out_path = os.path.join(WORKSPACE_ROOT, "index.html")
    today = date_str or datetime.utcnow().date().isoformat()
    updated_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    cards_html = ""
    total_articles = 0
    for niche in ALL_NICHES:
        items = by_niche.get(niche, [])
        total_articles += len(items)
        slug = niche_slug(niche)
        bg = NICHE_COLORS.get(niche, "#D9F2FF")
        top_title = _esc(items[0]["title"]) if items else "Open to view latest updates"
        top_src = _esc(items[0].get("source", "")) if items else ""
        cards_html += f"""
        <a href="./niches/{slug}/index.html" style="display:block;text-decoration:none;color:#000;background:{bg};border:4px solid #000;border-radius:14px;padding:18px;box-shadow:5px 5px 0 #000;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <span style="font-size:16px;font-weight:900;text-transform:uppercase;">{_esc(niche)}</span>
            <span style="background:#000;color:#CCFF00;padding:3px 8px;border-radius:12px;font-size:10px;font-weight:900;">{len(items)} NEWS</span>
          </div>
          <p style="margin:0 0 8px 0;font-size:13px;font-weight:800;line-height:1.35;">{top_title}</p>
          <div style="display:flex;justify-content:space-between;align-items:center;font-size:11px;font-weight:900;">
            <span>{top_src}</span>
            <span>OPEN niches/{slug}/index.html →</span>
          </div>
        </a>
        """

    master_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>INFLUVO — Daily News Hub ({today})</title>
</head>
<body style="margin:0;padding:24px;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#FCFCFD;color:#0D0D0D;">
  <div style="max-width:1080px;margin:0 auto;">
    <header style="background:#0D0D0D;color:#fff;border:4px solid #000;border-radius:16px;padding:24px;box-shadow:6px 6px 0 #CCFF00;margin-bottom:24px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:16px;">
      <div>
        <span style="background:#CCFF00;color:#000;padding:4px 10px;border-radius:20px;font-size:11px;font-weight:900;text-transform:uppercase;">HACKFLUENCE • DAILY NEWS ARCHIVE</span>
        <h1 style="margin:10px 0 4px 0;font-size:34px;font-weight:900;letter-spacing:-0.5px;">INFLUVO — ALL QUICK TOPICS</h1>
        <p style="margin:0;font-size:13px;color:#ddd;">Date: {today} • Updated: {updated_str} • {total_articles} live articles saved separately by niche</p>
      </div>
      <a href="http://localhost:3000/dashboard" style="background:#CCFF00;color:#000;border:3px solid #fff;padding:10px 18px;border-radius:10px;font-size:13px;font-weight:900;text-decoration:none;text-transform:uppercase;">Open Live Web App ↗</a>
    </header>

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px;">
      {cards_html}
    </div>
  </div>
</body>
</html>
"""
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(master_html)
    return out_path


def export_all_niche_html(by_niche: dict, date_str: str | None = None) -> dict:
    """Writes separate index.html files for every niche plus the root index.html."""
    if os.getenv("VERCEL"):
        return {"master": "", "niches": {}}
    written = {}
    for niche in ALL_NICHES:
        articles = by_niche.get(niche, [])
        written[niche] = write_niche_index_html(niche, articles, date_str=date_str)
    master = write_master_index_html(by_niche, date_str=date_str)
    logger.info(f"Exported master index.html ({master}) and {len(written)} separate niche index.html files.")
    return {"master": master, "niches": written}
