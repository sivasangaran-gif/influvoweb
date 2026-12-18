# INFLUVO: AI Creator Growth Engine ⚡
demo model :https://sivasangaran-gif.github.io/INFLUVO-AI/

INFLUVO is a premium, real-time Content Opportunity Engine and AI Assistant designed for modern creators. It detects emerging trends, computes personalized opportunity scores, designs high-CTR thumbnail layouts, structures scripts, drafts social posts, suggests music vibes, matches creators with target B2B sponsors, and compiles everything into a daily morning briefing delivered directly via email.

Built using a **Neo-Brutalist UI** design system for high-impact aesthetics.

---

## 🚀 Instant Startup (`fastrun`)

We have created one-click startup scripts to run both the FastAPI backend and Next.js frontend concurrently in separate terminal windows:

*   **Windows Command Prompt**: Run `fastrun.bat` in the project root folder.
*   **Windows PowerShell**: Run `.\fastrun.ps1` in the project root folder.

Alternatively, you can start them manually:
1.  **Backend (FastAPI)**:
    ```bash
    cd backend
    .\venv\Scripts\python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
    ```
2.  **Frontend (Next.js)**:
    ```bash
    cd frontend
    npm run dev
    ```

*   **Frontend Dashboard**: [http://localhost:3000](http://localhost:3000)
*   **Backend Health API**: [http://localhost:8000/api/health](http://localhost:8000/api/health)

---

## 🛠️ Architecture & Tech Stack

*   **Frontend**: Next.js 16 (App Router, Turbopack, TypeScript, Lucide Icons) styled with responsive Vanilla CSS and custom Neo-Brutalist elements.
*   **Backend**: FastAPI, SQLAlchemy (SQLite database), Pydantic schemas.
*   **AI Integration**: Depended on the production-ready `google-generativeai` SDK running on the `gemini-3.5-flash` model.
*   **Data Scraper**: Custom RSS feed and keyword extraction pipeline with mock database fallbacks for local sandboxed environments.

---

## ⚡ 10 Creator Slash Commands

Type any of the following slash commands in the chatbot to get immediate, highly customized creator blueprints:

| Command | Action / Niche Assistant Output |
|---|---|
| `/trends [topic]` | Run Trend Intelligence to discover and analyze metrics (Opportunity Score, Viral Probability). |
| `/content [topic]` | Generate high-performing platform drafts, posts, Hooks, and CTAs. |
| `/video [topic]` | Provide video titles, Hooks, minute-by-minute outlines, and YouTube Scripts. |
| `/edit [topic]` | Design a detailed video editing plan (Visuals, Text Overlays, Sound FX, retention tactics). |
| `/thumbnail [topic]` | Layout high-CTR thumbnail design concepts, fonts, and text copy. |
| `/hashtags [topic]` | Research high-performance niche-specific hashtags and search terms. |
| `/branddeals [topic]` | Suggest sponsorships, pitches, and write ready-to-copy brand cold outreach emails. |
| `/calendar [topic]` | Generate a 7-day distribution schedule showing optimal post times and formats. |
| `/growth [topic]` | Produce custom audience engagement tactics and monetization funnels. |
| `/viral [topic]` | Trigger the ultimate virality combo (Viral Score, Reel Script, YouTube Concept, retention loops). |

---

## 🎯 STRICT Personalization Filter Rules

All recommendations, briefs, scores, and chatbot replies are mathematically isolated and personalized according to the creator's profile:
1.  **Niche Isolation**: Trends are filtered and scored specifically against allowed niche keywords (e.g. Technology, AI, Marketing, Startups, Finance, Fitness) to prevent cross-niche leaks.
2.  **Audience Personalization**: Content is customized for target audience behaviors (Students focus on Careers/Skills; Professionals focus on Productivity/Leadership; Founders focus on Revenue/SaaS).
3.  **Regional & Platform Targeting**: Posting times and call-to-actions are aligned with the creator's active platform and target country.
