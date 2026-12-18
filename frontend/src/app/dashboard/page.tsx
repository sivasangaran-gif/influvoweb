"use client";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import InfluvoPanel from "./InfluvoPanel";
import { apiUrl } from "@/lib/api";
import { 
  TrendingUp, 
  Mail, 
  RefreshCw, 
  Layers, 
  Tv, 
  Linkedin, 
  Instagram, 
  Twitter, 
  Check, 
  ArrowLeft,
  DollarSign,
  Flame,
  Zap,
  Bell,
  AlertTriangle,
  HelpCircle,
  Briefcase,
  Award,
  Sparkles,
  Newspaper,
  ExternalLink
} from "lucide-react";

// Theme color definitions for each niche
const NICHE_THEMES: any = {
  "Technology": {
    bg: "bg-[#D9F2FF]",
    border: "border-blue-500",
    text: "text-blue-700",
    color: "#D9F2FF"
  },
  "AI": {
    bg: "bg-[#D6C7FF]",
    border: "border-purple-500",
    text: "text-purple-700",
    color: "#D6C7FF"
  },
  "Marketing": {
    bg: "bg-[#FFC8D6]",
    border: "border-pink-500",
    text: "text-pink-700",
    color: "#FFC8D6"
  },
  "Startups": {
    bg: "bg-[#FFE0B2]",
    border: "border-orange-500",
    text: "text-orange-700",
    color: "#FFE0B2"
  },
  "Finance": {
    bg: "bg-[#C8E6C9]",
    border: "border-green-500",
    text: "text-green-700",
    color: "#C8E6C9"
  },
  "Fitness": {
    bg: "bg-[#FFCDD2]",
    border: "border-red-500",
    text: "text-red-700",
    color: "#FFCDD2"
  },
  "Education": {
    bg: "bg-[#E0F7FA]",
    border: "border-cyan-500",
    text: "text-cyan-700",
    color: "#E0F7FA"
  },
  "Entertainment": {
    bg: "bg-[#FFF9C4]",
    border: "border-yellow-500",
    text: "text-yellow-700",
    color: "#FFF9C4"
  },
  "Lifestyle": {
    bg: "bg-[#E0F2F1]",
    border: "border-teal-500",
    text: "text-teal-700",
    color: "#E0F2F1"
  },
  "Politics": {
    bg: "bg-[#C5CAE9]",
    border: "border-indigo-500",
    text: "text-indigo-700",
    color: "#C5CAE9"
  },
  "Sports": {
    bg: "bg-[#E2F0D9]", // Sporty light green
    border: "border-green-600",
    text: "text-green-800",
    color: "#E2F0D9"
  }
};

// Helpers for mock generation
const randomInt = (min: number, max: number) => Math.floor(Math.random() * (max - min + 1)) + min;
const randomChoice = (arr: any[]) => arr[Math.floor(Math.random() * arr.length)];

const getMockTrendsForNiche = (creatorProfile: any) => {
  const niche = creatorProfile.niche || "Technology";
  const platform = creatorProfile.platform || "LinkedIn";
  const audience = creatorProfile.audience || "Students";
  const country = creatorProfile.country || "India";
  
  let topics = [];
  if (niche === "Marketing") {
    topics = [
      { title: "TikTok Search Engine Optimization (SEO) strategies", growth: 120, score: 92, platform: "Instagram" },
      { title: "Zero-click content: driving engagement without link clicks", growth: 140, score: 88, platform: "LinkedIn" },
      { title: "AI-generated video ads outperforming standard creatives", growth: 180, score: 94, platform: "YouTube" },
      { title: "Interactive calculator widgets for B2B lead generation", growth: 95, score: 85, platform: "LinkedIn" },
      { title: "Micro-influencer referral loops replacing Google search ads", growth: 110, score: 89, platform: "Twitter" }
    ];
  } else if (niche === "Startups") {
    topics = [
      { title: "Micro-SaaS products built and launched in a weekend", growth: 145, score: 95, platform: "YouTube" },
      { title: "Solo founders reaching $10k MRR using agentic employees", growth: 125, score: 93, platform: "LinkedIn" },
      { title: "Bootstrapping vs VC in the era of zero-cost AI engineering", growth: 85, score: 86, platform: "LinkedIn" },
      { title: "Building open-source developer-tool alternatives", growth: 160, score: 91, platform: "Twitter" },
      { title: "AI-first customer support workflows that cut costs by 80%", growth: 105, score: 89, platform: "LinkedIn" }
    ];
  } else if (niche === "AI") {
    topics = [
      { title: "Prompt injection protection and security in AI agents", growth: 150, score: 91, platform: "LinkedIn" },
      { title: "Autonomous research assistants for university assignments", growth: 130, score: 93, platform: "YouTube" },
      { title: "Voice-to-voice models with sub-100ms conversational latency", growth: 220, score: 96, platform: "Instagram" },
      { title: "Local LLMs running on personal laptops using Ollama", growth: 110, score: 88, platform: "YouTube" },
      { title: "LLM-as-a-judge pipelines replacing manual evaluations", growth: 90, score: 84, platform: "LinkedIn" }
    ];
  } else if (niche === "Politics") {
    topics = [
      { title: "AI deepfake detection and voter security in elections", growth: 175, score: 93, platform: "Twitter" },
      { title: "Micro-targeting voters using real-time social listening", growth: 140, score: 90, platform: "Twitter" },
      { title: "Decentralized autonomous organizations (DAOs) for lobbying", growth: 90, score: 85, platform: "LinkedIn" },
      { title: "Open-source voting verification protocols on blockchain", growth: 120, score: 89, platform: "YouTube" },
      { title: "Algorithmic bias audits for public sector decision engines", growth: 110, score: 87, platform: "LinkedIn" }
    ];
  } else if (niche === "Finance") {
    topics = [
      { title: "DeFi yield optimization protocols powered by AI agents", growth: 160, score: 91, platform: "YouTube" },
      { title: "Algorithmic day trading tools for retail stock investors", growth: 140, score: 89, platform: "Twitter" },
      { title: "Fractional real estate investing platforms using smart contracts", growth: 115, score: 87, platform: "Instagram" },
      { title: "Personal finance planners integrating local bank APIs", growth: 95, score: 86, platform: "YouTube" },
      { title: "Micro-pensions and automated crypto savings widgets", growth: 130, score: 88, platform: "Instagram" }
    ];
  } else if (niche === "Fitness") {
    topics = [
      { title: "AI pose correction cameras for home workout apps", growth: 190, score: 94, platform: "Instagram" },
      { title: "Hyper-personalized macro diets using bio-wearable logs", growth: 150, score: 92, platform: "YouTube" },
      { title: "Hybrid gym memberships integrating virtual trainers", growth: 80, score: 85, platform: "Instagram" },
      { title: "Cold plunge recovery therapy routines and protocols", growth: 210, score: 93, platform: "Instagram" },
      { title: "Gamified running groups competing in virtual worlds", growth: 130, score: 88, platform: "YouTube" }
    ];
  } else if (niche === "Education") {
    topics = [
      { title: "Student productivity hacks using NotebookLM audio guides", growth: 180, score: 92, platform: "LinkedIn" },
      { title: "AI learning tools replacing traditional standard tests", growth: 95, score: 86, platform: "YouTube" },
      { title: "Career networks matching students to micro-internships", growth: 110, score: 89, platform: "LinkedIn" },
      { title: "VR headsets for interactive vocational classroom training", growth: 125, score: 88, platform: "YouTube" },
      { title: "Online certification courses getting university credits", growth: 65, score: 82, platform: "LinkedIn" }
    ];
  } else if (niche === "Entertainment") {
    topics = [
      { title: "Viral OTT movie releases driving massive discussion trends", growth: 240, score: 94, platform: "Instagram" },
      { title: "Celebrity social updates transforming meme culture trends", growth: 310, score: 95, platform: "YouTube" },
      { title: "AI vocal covers of trending pop stars triggering copyright battles", growth: 195, score: 92, platform: "YouTube" },
      { title: "Short-form interactive episodes replacing standard series", growth: 135, score: 87, platform: "Instagram" },
      { title: "Decentralized music platforms for indie streaming", growth: 70, score: 81, platform: "Twitter" }
    ];
  } else if (niche === "Lifestyle") {
    topics = [
      { title: "Minimalist digital detox retreats growing in popularity", growth: 115, score: 88, platform: "Instagram" },
      { title: "Sustainable thrift fashion trends scaling on social platforms", growth: 140, score: 91, platform: "Instagram" },
      { title: "Morning wellness routines incorporating breathwork and fasting", growth: 95, score: 86, platform: "YouTube" },
      { title: "Biohacking sleep spaces using soundscapes and temp beds", growth: 80, score: 83, platform: "Instagram" },
      { title: "Intentional calendar blocking systems for stress management", growth: 125, score: 89, platform: "LinkedIn" }
    ];
  } else if (niche === "Sports") {
    topics = [
      { title: "FIFA World Cup 2026 scheduling updates and venues", growth: 210, score: 93, platform: "YouTube" },
      { title: "Cricket ICC T20 World Cup qualifiers match analysis", growth: 140, score: 89, platform: "YouTube" },
      { title: "Formula 1 new aerodynamics regulations for 2026 cars", growth: 95, score: 86, platform: "LinkedIn" },
      { title: "Wearable sports tech tracking athlete biometric loads in real-time", growth: 75, score: 82, platform: "Instagram" },
      { title: "Esports championship viewership breaking world records", growth: 130, score: 88, platform: "YouTube" }
    ];
  } else {
    topics = [
      { title: "Vibe coding: building apps entirely with AI chat prompts", growth: 340, score: 96, platform: "LinkedIn" },
      { title: "Local-first apps using CRDTs and SQLite in browser", growth: 115, score: 87, platform: "YouTube" },
      { title: "Rust-based web frameworks replacing legacy Node.js", growth: 140, score: 90, platform: "YouTube" },
      { title: "WebGPU rendering in mobile web browsers", growth: 85, score: 84, platform: "LinkedIn" },
      { title: "Apple Intelligence integration guides for iOS developers", growth: 210, score: 93, platform: "YouTube" }
    ];
  }

  // Shuffle topics array to keep it dynamic and fresh in offline mode
  const shuffledTopics = [...topics].sort(() => Math.random() - 0.5);

  return shuffledTopics.map((t, idx) => {
    const cleanTitle = t.title.split(":")[0].replace("AI", "").trim();
    const upvotes = Math.floor(t.growth * 3.5) + randomInt(10, 100);
    const comments = Math.floor(upvotes * 0.4) + randomInt(5, 50);
    
    // Viral parameters
    const probability = Math.min(99, Math.max(70, t.score + randomInt(-3, 3)));
    const risk = probability > 90 ? "Low" : "Medium";
    const window = `${randomInt(5, 9)} Days`;
    const heat = probability > 93 ? "Viral" : probability > 88 ? "Hot" : "Rising";
    const revenue = probability > 92 ? "Very High" : "High";
    const creators = randomInt(8, 25);
    
    // 24 hour rule: generate published time between 1 and 23 hours ago
    const hoursAgo = randomInt(1, 23);
    const freshnessScore = hoursAgo <= 1 ? 100 : hoursAgo <= 3 ? 90 : hoursAgo <= 6 ? 80 : hoursAgo <= 12 ? 70 : 60;
    const publishedTimeStr = `Published ${hoursAgo} hours ago`;
    const displayBadgeStr = `🔴 LIVE Published: ${hoursAgo}h ago`;
    
    const sourceChoices = [
      "Google Trends", "GitHub Trending", "Reddit", "TechCrunch", 
      "Product Hunt", "Bloomberg", "Variety", "ESPN", "CNBC"
    ];
    const trendSource = randomChoice(sourceChoices);
    
    const hashVal = Array.from(t.title).reduce((acc: number, char: string) => acc + char.charCodeAt(0), 0) % 3;
    
    // 1. YouTube
    let yt_title = "";
    let yt_concept = "";
    let yt_thumb = "";
    if (hashVal === 0) {
      yt_title = `I tried ${cleanTitle} for 7 days (Here is what happened)`;
      yt_concept = `Vlog-style experiment showing the real-world application and workflow speed of ${t.title} for ${audience}.`;
      yt_thumb = `Split screen showing a stressed ${audience} on the left with a red cross, and an automated AI avatar on the right with a green checkmark.`;
    } else if (hashVal === 1) {
      yt_title = `The Ultimate Guide to ${cleanTitle} (No BS)`;
      yt_concept = `Step-by-step tutorial explaining how ${t.title} works from scratch, tailored specifically for ${audience}.`;
      yt_thumb = `Dark neon brutalist thumbnail showing the text '${cleanTitle.toUpperCase()}' in huge green letters with a 10x badge.`;
    } else {
      yt_title = `Is ${cleanTitle} actually worth it?`;
      yt_concept = `Critical review comparing ${t.title} to existing alternatives in the market for ${audience} in ${country}.`;
      yt_thumb = `An analytics chart pointing dramatically upwards, with a cutout of a face looking shocked.`;
    }

    // 2. Instagram
    const ig_tags = [`#${niche.toLowerCase()}`, "#productivity", "#aitools", "#creatoreconomy", `#${audience.toLowerCase()}`];
    let ig_concept = "";
    let ig_script = "";
    let ig_caption = "";
    if (hashVal === 0) {
      ig_concept = `Show a quick 15-second screen recording demonstrating ${t.title} in action, starting with a bold text hook.`;
      ig_script = `[0:00 - 0:03] (Hook - text on screen: 'Stop doing this manually!')\nHey guys! If you are still doing this the old way in ${niche}, you are falling behind.\n[0:03 - 0:10] (Show screen walkthrough of ${t.title})\nLook at how easily this handles the heavy lifting in seconds.\n[0:10 - 0:15] (Call to Action)\nDrop a comment with '${niche.toUpperCase()}' and I'll send you my secret template!`;
      ig_caption = `🚀 This new trend (${t.title}) is a game changer for ${audience}. Say goodbye to hours of wasted time and hello to productivity.`;
    } else if (hashVal === 1) {
      ig_concept = `A high-energy reel walking through a 3-step setup of ${t.title}.`;
      ig_script = `[0:00 - 0:03] (Hook: 'This 1 change saved me 10 hours this week')\nSeriously, if you're a ${audience}, you need to pay attention to ${t.title}.\n[0:03 - 0:10] (Show three simple setup steps on screen)\nStep 1: Open the tool. Step 2: Input your parameters. Step 3: Run the automation.\n[0:10 - 0:15] (CTA)\nCheck out the link in my bio to get started!`;
      ig_caption = `🔥 Stop trading time for labor. Here is how ${t.title} can save you 10+ hours a week starting today.`;
    } else {
      ig_concept = `A talking-head reel calling out a major mistake creators or professionals make with ${t.title}.`;
      ig_script = `[0:00 - 0:03] (Hook: 'The biggest mistake ${audience} make in ${niche}')\nMost people think ${t.title} is just a hype train, but they are using it completely wrong.\n[0:03 - 0:10] (Show correct vs incorrect method side-by-side)\nInstead of doing a full manual setup, let the automated agents handle the workflow.\n[0:10 - 0:15] (CTA)\nSave this reel for later and share it with a friend!`;
      ig_caption = `⚠️ Are you making this mistake? Don't miss out on the early leverage window for ${t.title}.`;
    }

    // 3. LinkedIn
    let li_post = "";
    if (hashVal === 0) {
      li_post = `If you're in the ${niche} space, you cannot ignore this trend:\n\n👉 ${t.title}\n\nI've spent the last few days analyzing this shift, and here are the 3 major takeaways you need to know:\n\n1️⃣ Workflow efficiency will skyrocket.\n2️⃣ Access is democratized.\n3️⃣ The skill gap is narrowing.\n\nWhat are your thoughts? Is this a flash in the pan, or is it here to stay?\n\n#leadership #innovation #${niche.toLowerCase()}`;
    } else if (hashVal === 1) {
      li_post = `A major shift is happening in the ${niche} space, and it revolves around ${t.title}.\n\nHere is a quick breakdown of what this means for ${audience}:\n\n• Traditional processes are being replaced by automated pipelines.\n• Cost of execution is dropping significantly.\n• Early adopters are seeing a 10x leverage in output.\n\nIf you aren't integrating this into your strategy yet, you are operating at a disadvantage.\n\n#business #strategy #${niche.toLowerCase()} #futureofwork`;
    } else {
      li_post = `Everyone is talking about ${t.title} in the ${niche} sector. But is it worth the hype?\n\nAfter digging into the metrics and testing it with a few projects, here is my honest take:\n\nThe Good: Highly scalable, low entry barrier, immediate ROI.\nThe Bad: High initial learning curve, noisy market environment.\n\nConclusion: It's not a fad. It's a fundamental workflow shift. Prepare accordingly.\n\n#technology #productivity #${niche.toLowerCase()}`;
    }

    // 4. Twitter (threads)
    let tw_thread: string[] = [];
    if (hashVal === 0) {
      tw_thread = [
        `1/ A massive shift is happening right now in ${niche} with ${t.title}. If you're a ${audience}, here is why you should care. 👇 Thread`,
        `2/ Traditionally, this required complex setups. Now, simple prompt-based orchestrations let you automate the entire pipeline overnight.`,
        `3/ Want to get started? Check my bio for a step-by-step cheatsheet or comment below and I'll DM it to you!`
      ];
    } else if (hashVal === 1) {
      tw_thread = [
        `1/ ${t.title} is blowing up. Here are the best ways to get started as a ${audience} today. 👇 Thread`,
        `2/ Find the right tool stack for ${niche}. Build a minimal pipeline to automate the repeating tasks. Test it on a small project.`,
        `3/ Don't get left behind. If you found this useful, RT the first tweet and follow me for more real-time insights!`
      ];
    } else {
      tw_thread = [
        `1/ We are witnessing a massive transition in ${niche} due to ${t.title}. Here is what the next 6 months will look like. 👇`,
        `2/ More tools will build native support. The skill shift will transition from coding to workflow orchestration. Margin will capture the most value.`,
        `3/ What are your thoughts on this? Let me know in the comments!`
      ];
    }

    const sponsors = [
      niche === "AI" ? "OpenAI" : niche === "Startups" ? "Stripe" : "Notion",
      niche === "Marketing" ? "HubSpot" : niche === "Fitness" ? "Whoop" : "Vercel",
      "SaaS Tool suites"
    ];

    // Step 4 Personalization Focus Mapping
    const audience_weights: any = {
      "Students": "Career, Learning, Internships, Skills",
      "Professionals": "Productivity, Industry News, Networking",
      "Creators": "Audience Growth, Monetization, Virality",
      "Founders": "Revenue, SaaS, Funding"
    };
    const focusText = audience_weights[audience] || "General productivity and workflows";

    return {
      trend_id: `mock_t_${idx + 1}`,
      title: t.title,
      score: t.score,
      growth: t.growth,
      scores_breakdown: {
        niche_match: 100,
        audience_match: randomInt(85, 96),
        search_growth: randomInt(75, 95),
        freshness: freshnessScore,
        engagement_growth: randomInt(80, 95),
        monetization_potential: randomInt(85, 98),
        competition_level: creators * 2,
        final_score: t.score
      },
      content: {
        trend_name: t.title,
        source: trendSource,
        published_time: publishedTimeStr,
        display_badge: displayBadgeStr,
        freshness_score: freshnessScore,
        category: niche,
        growth_percentage: t.growth,
        opportunity_score: t.score,
        virality_score: probability,
        viral_probability: probability,
        competition_score: creators * 2,
        why_it_matters: `This trend is scaling rapidly due to high demand among ${audience} looking to optimize their daily ${niche} workflows in ${country}.`,
        why_it_matches_user: `Tailored for ${audience} in ${niche} — matches your focus on ${focusText}.`,
        best_content_angle: `Highlight the exact workflows that allow ${audience} to adapt to ${cleanTitle} in under 5 minutes.`,
        best_platform: t.platform,
        best_posting_time: randomChoice(["8:00 AM", "12:30 PM", "7:30 PM", "9:00 PM"]),
        suggested_hashtags: ig_tags,
        viral_predictor: {
          probability: probability,
          saturation_risk: risk,
          growth_window: window
        },
        heat_meter: heat,
        revenue_potential: revenue,
        competitor_gap: `Only ${creators} creators have posted about this trend in the last 48 hours.`,
        smart_alert: `Post within next ${hoursAgo} hours to maximize reach.`,
        growth_assistant: {
          angle: `Focus on how ${cleanTitle} saves hours of manual work for ${audience}.`,
          hook: `The hidden ${niche} tool that ${audience} are using to 10x their productivity.`,
          cta: `Comment '${niche.toUpperCase()}' for the secret setup template!`,
          hashtags: ig_tags
        },
        sources_badges: ["Google Trends", "Reddit", "News", "YouTube", "X"].slice(0, randomInt(2, 4)),
        youtube: {
          title: yt_title,
          concept: yt_concept,
          thumbnail: yt_thumb
        },
        instagram: {
          concept: ig_concept,
          script: ig_script,
          caption: ig_caption,
          hashtags: ig_tags
        },
        linkedin: {
          post: li_post
        },
        twitter: {
          thread: tw_thread
        },
        brand_partners: sponsors,
        brand_category: sponsors.join(", "),
        posting_time: "8:00 AM",
        affiliate_opportunities: [`${niche} software affiliate code`, "Creator tool referral link"],
        monetization_ideas: ["Sponsor newsletter integration", "Premium resource library", "1-on-1 implementation consult"]
      }
    };
  });
};

export default function Dashboard() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [backendActive, setBackendActive] = useState(false);
  const [llmModel, setLlmModel] = useState("gemini-3.1-flash-lite");
  const [creator, setCreator] = useState<any>(null);
  
  // Live Daily News across all quick topics
  const [dailyNews, setDailyNews] = useState<any[]>([]);
  const [newsTopicFilter, setNewsTopicFilter] = useState<string>("All");
  const [newsLoading, setNewsLoading] = useState(false);
  const [newsUpdatedAt, setNewsUpdatedAt] = useState<string>("");
  const [newsError, setNewsError] = useState<string>("");
  
  // Brief details
  const [brief, setBrief] = useState<any>(null);
  const [activeTrendIdx, setActiveTrendIdx] = useState(0);
  const [activeTab, setActiveTab] = useState<"linkedin" | "youtube" | "instagram" | "twitter" | "sponsorships">("linkedin");
  const [copiedText, setCopiedText] = useState(false);
  const [showEmailPreview, setShowEmailPreview] = useState(false);
  const [emailSending, setEmailSending] = useState(false);

  const handleSendEmailBrief = async () => {
    if (!creator) return;
    setEmailSending(true);
    try {
      const res = await fetch(apiUrl("/api/newsletter/trigger-daily"), {
        method: "POST"
      });
      if (res.ok) {
        alert(`Personalized daily brief has been compiled and safely queued for dispatch to ${creator.email}! 🚀`);
      } else {
        alert("Failed to queue brief delivery.");
      }
    } catch (e) {
      alert("Error contacting newsletter automation engine.");
    } finally {
      setEmailSending(false);
    }
  };

  // Scan states for Demo Magic loading screen overlay
  const [scanStep, setScanStep] = useState(0); // 0 = idle, 1 = scanning, 2 = analyzing, 3 = scoring, 4 = generating

  const loadDailyNews = async (countryVal: string, forceRefresh: boolean = false) => {
    setNewsLoading(true);
    setNewsError("");
    try {
      const url = apiUrl(`/api/news/daily?country=${encodeURIComponent(countryVal || "India")}${forceRefresh ? "&refresh=true" : ""}`);
      const res = await fetch(url);
      if (res.ok) {
        const data = await res.json();
        setDailyNews(data.items || []);
        setNewsUpdatedAt(data.date || new Date().toISOString().split("T")[0]);
      } else {
        setNewsError(`Live news service returned status ${res.status}. Click Refresh Live News to retry.`);
      }
    } catch (e) {
      console.warn("Could not load live daily news feed:", e);
      setNewsError("Could not reach the live news API. Ensure backend is running on port 8000.");
    } finally {
      setNewsLoading(false);
    }
  };

  // Load creator data from localstorage on mount
  useEffect(() => {
    // 1. Detect if API backend is alive and fetch active LLM info
    fetch(apiUrl("/api/health"))
      .then(async (res) => {
        if (res.ok) {
          setBackendActive(true);
          try {
            const data = await res.json();
            if (data?.llm?.model) setLlmModel(data.llm.model);
          } catch {}
        }
      })
      .catch(() => setBackendActive(false));

    // 2. Fetch stored profile
    const stored = localStorage.getItem("influvo_creator");
    if (!stored) {
      router.push("/");
      return;
    }
    
    const parsedCreator = JSON.parse(stored);
    setCreator(parsedCreator);

    // 3. Load daily brief and live daily news across all quick topics
    loadCreatorBrief(parsedCreator);
    loadDailyNews(parsedCreator.country || "India");
  }, []);

  const loadCreatorBrief = async (creatorProfile: any) => {
    setLoading(true);
    let loaded = false;
    
    try {
      const briefResponse = await fetch(apiUrl(`/api/briefs/${encodeURIComponent(creatorProfile.email)}`));
      if (briefResponse.ok) {
        const briefData = await briefResponse.json();
        if (briefData.trends && briefData.trends.length > 0) {
          setBrief(briefData);
          loaded = true;
        }
      }
    } catch (e) {
      console.log("Could not load brief from API, rendering custom demo mockup.");
    }

    if (!loaded) {
      const trends = getMockTrendsForNiche(creatorProfile);
      setBrief({
        brief_date: new Date().toISOString().split("T")[0],
        creator: creatorProfile,
        trends: trends
      });
    }
    setLoading(false);
  };

  const pollScanStatus = (creatorEmail: string): Promise<any> => {
    return new Promise((resolve) => {
      let attempts = 0;
      const interval = setInterval(async () => {
        attempts++;
        try {
          const encodedEmail = encodeURIComponent(creatorEmail);
          const statusRes = await fetch(apiUrl(`/api/scan/status/${encodedEmail}`));
          if (statusRes.ok) {
            const data = await statusRes.json();
            
            // Map status strings to scanStep
            if (data.status === "scanning") {
              setScanStep(1);
            } else if (data.status === "analyzing") {
              setScanStep(2);
            } else if (data.status === "scoring") {
              setScanStep(3);
            } else if (data.status === "generating") {
              setScanStep(4);
            } else if (data.status === "completed" || data.status === "error" || (data.status === "idle" && attempts >= 3) || attempts >= 75) {
              clearInterval(interval);
              // Fetch latest brief
              const briefRes = await fetch(apiUrl(`/api/briefs/${encodedEmail}`));
              if (briefRes.ok) {
                const briefData = await briefRes.json();
                resolve(briefData);
              } else {
                resolve(null);
              }
            }
          } else if (attempts >= 75) {
            clearInterval(interval);
            resolve(null);
          }
        } catch (e) {
          console.error("Error polling scan status:", e);
          if (attempts >= 75) {
            clearInterval(interval);
            resolve(null);
          }
        }
      }, 1000);
    });
  };

  const handleTriggerBrief = async () => {
    if (!creator) return;
    
    setScanStep(1);
    
    if (backendActive) {
      try {
        const trigger = await fetch(apiUrl("/api/cron/trigger"), { method: "POST" });
        if (trigger.ok) {
          const fetchedData = await pollScanStatus(creator.email);
          if (fetchedData && fetchedData.trends) {
            setBrief(fetchedData);
          }
        }
      } catch (err) {
        console.error("API error during brief scan:", err);
      }
      setScanStep(0);
    } else {
      // Simulation mode
      const fetchPromise = new Promise<any>((resolve) => {
        setTimeout(() => {
          const freshTrends = getMockTrendsForNiche(creator);
          const updatedTrends = freshTrends.map(t => ({
            ...t,
            score: Math.min(99, Math.max(75, t.score + randomInt(-2, 2))),
            growth: Math.max(20, t.growth + randomInt(-15, 20))
          }));
          resolve({
            brief_date: new Date().toISOString().split("T")[0],
            creator: creator,
            trends: updatedTrends
          });
        }, 3200);
      });

      setTimeout(() => setScanStep(2), 1200);
      setTimeout(() => setScanStep(3), 2400);
      setTimeout(() => setScanStep(4), 3600);
      setTimeout(async () => {
        const fetchedData = await fetchPromise;
        if (fetchedData && fetchedData.trends) {
          setBrief(fetchedData);
        }
        setScanStep(0);
      }, 4800);
    }
  };

  // Quick switch niche on the dashboard (updates theme dynamically & scans new trends)
  const handleQuickNicheSwitch = async (newNiche: string) => {
    if (!creator || scanStep > 0) return;
    
    const updatedCreator = { ...creator, niche: newNiche };
    setCreator(updatedCreator);
    localStorage.setItem("influvo_creator", JSON.stringify(updatedCreator));
    
    setScanStep(1);
    
    if (backendActive) {
      try {
        const registerResponse = await fetch(apiUrl("/api/register"), {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(updatedCreator)
        });
        
        if (registerResponse.ok) {
          const fetchedData = await pollScanStatus(updatedCreator.email);
          if (fetchedData && fetchedData.trends) {
            setBrief(fetchedData);
            setActiveTrendIdx(0);
          }
        }
      } catch (err) {
        console.error("API error during quick niche switch:", err);
      }
      setScanStep(0);
    } else {
      const fetchPromise = new Promise<any>((resolve) => {
        setTimeout(() => {
          const freshTrends = getMockTrendsForNiche(updatedCreator);
          resolve({
            brief_date: new Date().toISOString().split("T")[0],
            creator: updatedCreator,
            trends: freshTrends
          });
        }, 3200);
      });

      setTimeout(() => setScanStep(2), 1200);
      setTimeout(() => setScanStep(3), 2400);
      setTimeout(() => setScanStep(4), 3600);
      setTimeout(async () => {
        const fetchedData = await fetchPromise;
        if (fetchedData && fetchedData.trends) {
          setBrief(fetchedData);
          setActiveTrendIdx(0);
        }
        setScanStep(0);
      }, 4800);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedText(true);
    setTimeout(() => setCopiedText(false), 2000);
  };

  if (!creator || !brief || !brief.trends) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#FCFCFD] font-sans relative overflow-hidden">
        <div className="absolute top-[-100px] left-[-100px] w-[350px] h-[350px] rounded-full bg-[#FFC8D6]/30 blur-3xl -z-10" />
        <div className="absolute bottom-[-150px] right-[-100px] w-[450px] h-[450px] rounded-full bg-[#CCFF00]/20 blur-3xl -z-10" />
        
        <div className="flex flex-col items-center space-y-4 bg-white border-4 border-black p-8 rounded-2xl neo-shadow-lg max-w-sm text-center">
          <div className="relative flex h-12 w-12 items-center justify-center">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#CCFF00] opacity-75"></span>
            <RefreshCw className="w-8 h-8 text-black animate-spin relative z-10" />
          </div>
          <p className="font-black text-sm uppercase tracking-wider text-black">COMPILING TRENDS...</p>
          <span className="text-[10px] text-gray-500 font-bold uppercase">Syncing signals & analyzing niche suitability</span>
        </div>
      </div>
    );
  }

  const activeTrend = brief.trends[activeTrendIdx] || brief.trends[0];
  const activeContent = activeTrend.content || {};

  // Extract Niche theme color options
  const theme = NICHE_THEMES[creator.niche] || NICHE_THEMES["Technology"];

  // Mapping trend metrics strictly
  const category = activeContent.category || activeTrend.details?.category || creator.niche;
  const growthPercentage = activeContent.growth_percentage || activeTrend.growth;
  const opportunityScore = activeContent.opportunity_score || activeTrend.score;
  const viralProbability = activeContent.viral_probability || activeContent.viral_predictor?.probability || 85;
  const whyItMatters = activeContent.why_it_matters || "This trend is scaling rapidly due to high commercial intent.";
  const whyItMatchesUser = activeContent.why_it_matches_user || `Perfect matches for ${creator.audience} looking to build authority.`;
  const bestContentAngle = activeContent.best_content_angle || "Share practical workflows demonstrating speed gains.";
  const bestPlatform = activeContent.best_platform || creator.platform || "LinkedIn";
  const bestPostingTime = activeContent.best_posting_time || activeContent.posting_time || "8:00 AM";
  const suggestedHashtags = activeContent.suggested_hashtags || activeContent.growth_assistant?.hashtags || ["#growth"];

  const heatMeter = activeContent.heat_meter || "Rising";
  const revenuePotential = activeContent.revenue_potential || "High";
  const competitorGap = activeContent.competitor_gap || "Only 15 creators have posted about this trend in the last 48 hours.";
  const smartAlert = activeContent.smart_alert || "Post within next 6 hours to maximize reach.";
  const publishedTime = activeContent.published_time || "Last 72 hours";
  const competitionScore = activeContent.competition_score || activeTrend.scores_breakdown?.competition_level || 40;

  // New freshness and display badge properties
  const displayBadge = activeContent.display_badge || `🔴 LIVE TREND Published: ${publishedTime}`;
  const freshnessScore = activeContent.freshness_score || activeTrend.details?.freshness_score || 80;
  const trendHeat = activeContent.trend_heat || `🟡 ${heatMeter}`;
  const estimatedGrowthWindow = activeContent.estimated_growth_window_remaining || activeContent.viral_predictor?.growth_window || "7 Days";
  const viralityScore = activeContent.virality_score || viralProbability;
  
  const viralPredictor = activeContent.viral_predictor || {
    probability: viralProbability,
    saturation_risk: "Low",
    growth_window: "7 Days"
  };
  
  const growthAssistant = activeContent.growth_assistant || {
    angle: bestContentAngle,
    hook: "This shifts everything in our workflow. Here is what you need to know.",
    cta: `Drop a comment with '${creator.niche.toUpperCase()}' for details!`,
    hashtags: suggestedHashtags
  };

  const sourcesBadges = activeContent.sources_badges || ["Google Trends", "Reddit", "News"];
  const brandPartners = activeContent.brand_partners || [activeContent.brand_category || "SaaS products"];
  const affiliateOpportunities = activeContent.affiliate_opportunities || ["Discount referral links", "Brand affiliate signup"];
  const monetizationIdeas = activeContent.monetization_ideas || ["Sponsor post", "Templates library"];

  return (
    <div className="min-h-screen grid-bg py-8 px-4 md:px-8 flex flex-col items-center justify-start relative overflow-hidden font-sans">
      
      {/* Dynamic Niche Colored Decorative Background Blobs */}
      <div className="absolute top-[-100px] left-[-100px] w-[350px] h-[350px] rounded-full blur-3xl -z-10 transition-all duration-500" 
           style={{ backgroundColor: `${theme.color}40` }} />
      <div className="absolute bottom-[-150px] right-[-100px] w-[450px] h-[450px] rounded-full bg-[#CCFF00]/10 blur-3xl -z-10" />

      {/* Navbar Banner */}
      <div className="max-w-4xl w-full flex flex-col md:flex-row items-center justify-between gap-4 mb-6 relative z-10 px-1">
        <div className="flex items-center justify-between w-full md:w-auto gap-3 shrink-0">
          <button
            onClick={() => router.push("/")}
            className="flex items-center space-x-2 px-3 py-2 bg-white border-2 border-black rounded-lg text-xs font-black uppercase neo-btn cursor-pointer shrink-0"
          >
            <ArrowLeft className="w-4 h-4 text-black" />
            <span>Edit Profile</span>
          </button>
          
          <div className="flex md:hidden items-center space-x-2 bg-black text-white text-[10px] font-black px-4 py-1.5 rounded-full border border-black neo-shadow shrink-0">
            <span className={`w-2 h-2 rounded-full ${backendActive ? "bg-emerald-400 animate-ping" : "bg-orange-400"}`} />
            <span>{backendActive ? "API CONNECTED" : "OFFLINE DEMO"}</span>
          </div>
        </div>

        <div className="flex items-center space-x-2 bg-white border-2 border-black rounded-xl px-3 py-1.5 shadow-[2px_2px_0px_0px_#000] shrink-0">
          <img src="/logo.png" alt="INFLUVO Logo" className="w-6 h-6 border border-black rounded bg-white object-contain" />
          <span className="text-sm font-black tracking-tight text-black uppercase">INFLUVO</span>
        </div>

        <div className="hidden md:flex items-center space-x-2 bg-black text-white text-[10px] font-black px-4 py-1.5 rounded-full border border-black neo-shadow shrink-0">
          <span className={`w-2 h-2 rounded-full ${backendActive ? "bg-emerald-400 animate-ping" : "bg-orange-400"}`} />
          <span>{backendActive ? "API CONNECTED" : "OFFLINE DEMO"}</span>
        </div>
      </div>

      {/* MAIN CONTAINER (Brutalist Device Frame - Standalone Widget) */}
      <div className="max-w-4xl w-full bg-white border-4 border-black rounded-2xl neo-shadow-lg overflow-hidden flex flex-col relative z-10 mb-12">
        
        {/* Top Window Bar */}
        <div className="bg-zinc-100 border-b-4 border-black p-3.5 flex items-center justify-between rounded-t-xl">
          <div className="flex items-center space-x-2">
            <span className="w-3.5 h-3.5 rounded-full bg-red-500 border-2 border-black" />
            <span className="w-3.5 h-3.5 rounded-full bg-yellow-400 border-2 border-black" />
            <span className="w-3.5 h-3.5 rounded-full bg-green-500 border-2 border-black" />
          </div>
          <span className="text-xs font-black tracking-widest text-black uppercase">
            INFLUVO INTEL PANEL
          </span>
          <div className="w-3.5 h-3.5 rounded-full bg-zinc-300 border-2 border-black" />
        </div>

        {/* Quick Switch Niche preset bar (Theme Changer visual upgrade) */}
        <div className="bg-zinc-50 border-b-4 border-black p-3 flex flex-col md:flex-row items-start md:items-center justify-between gap-3">
          <span className="text-[10px] font-black uppercase text-gray-700">Quick Switch Niche:</span>
          <div className="flex flex-wrap gap-1.5 py-1">
            {["Technology", "AI", "Marketing", "Startups", "Finance", "Fitness", "Education", "Entertainment", "Lifestyle", "Politics", "Sports"].map((n) => {
              const itemTheme = NICHE_THEMES[n] || NICHE_THEMES["Technology"];
              const isActive = creator.niche === n;
              return (
                <button
                  key={n}
                  onClick={() => handleQuickNicheSwitch(n)}
                  disabled={scanStep > 0}
                  className={`px-2.5 py-1.5 rounded-lg border-2 border-black text-[9px] font-black uppercase transition-all duration-100 cursor-pointer disabled:opacity-60 ${
                    isActive 
                      ? `${itemTheme.bg} text-black translate-x-[1px] translate-y-[1px] neo-shadow` 
                      : "bg-white text-gray-500 hover:bg-zinc-100"
                  }`}
                >
                  {n}
                </button>
              );
            })}
          </div>
        </div>

        {/* Dashboard Content */}
        <div className="p-5 space-y-5">
          
          {/* Trend Selector Pills */}
          <div className="space-y-2">
            <span className="text-[11px] font-black uppercase text-gray-500 block">Select Trend Analysis Opportunity</span>
            <div className="grid grid-cols-5 gap-2">
              {brief.trends.slice(0, 5).map((t: any, index: number) => (
                <button
                  key={t.trend_id}
                  onClick={() => setActiveTrendIdx(index)}
                  className={`py-2 px-1 border-2 border-black rounded-lg text-xs font-black uppercase transition-all duration-100 cursor-pointer text-center ${
                    activeTrendIdx === index
                      ? `${theme.bg} text-black translate-x-[1px] translate-y-[1px] neo-shadow`
                      : "bg-zinc-50 text-gray-500 hover:bg-zinc-100"
                  }`}
                >
                  Trend #{index + 1}
                </button>
              ))}
            </div>
          </div>

          {/* Widget 1: TOP TREND TODAY (Theme Background changes dynamically) */}
          <div className={`border-4 border-black p-5 rounded-xl neo-shadow relative overflow-hidden transition-all duration-500 ${theme.bg}`}>
            <div className="absolute top-0 right-0 w-24 h-24 bg-[#CCFF00]/5 rounded-full blur-xl pointer-events-none" />
            
            {/* 5 Brutalist Badges */}
            <div className="flex flex-wrap gap-2 mb-4">
              <span className="bg-black text-white text-[10px] font-black uppercase py-1 px-2.5 rounded border-2 border-black neo-shadow-sm flex items-center space-x-1">
                <span>🔴 LIVE</span>
                <span className="text-[#CCFF00] font-black">{publishedTime}</span>
              </span>
              <span className="bg-white text-black text-[10px] font-black uppercase py-1 px-2.5 rounded border-2 border-black neo-shadow-sm flex items-center space-x-1">
                <span>📈 Growth:</span>
                <span className="text-emerald-600 font-extrabold">+{growthPercentage}%</span>
              </span>
              <span className="bg-white text-black text-[10px] font-black uppercase py-1 px-2.5 rounded border-2 border-black neo-shadow-sm flex items-center space-x-1">
                <span>🎯 Opportunity:</span>
                <span className="text-blue-600 font-extrabold">{opportunityScore}/100</span>
              </span>
              <span className="bg-white text-black text-[10px] font-black uppercase py-1 px-2.5 rounded border-2 border-black neo-shadow-sm flex items-center space-x-1">
                <span>🚀 Viral Chance:</span>
                <span className="text-purple-600 font-extrabold">{viralityScore}%</span>
              </span>
              <span className="bg-white text-black text-[10px] font-black uppercase py-1 px-2.5 rounded border-2 border-black neo-shadow-sm flex items-center space-x-1">
                <span>⏳ Trend Window Left:</span>
                <span className="text-amber-600 font-extrabold">{estimatedGrowthWindow}</span>
              </span>
            </div>

            <h2 className="text-lg md:text-2xl font-black text-black tracking-tight leading-tight uppercase">
              {activeTrend.title}
            </h2>
            <div className="text-xs font-medium text-gray-800 space-y-1.5 mt-3 border-t border-black/15 pt-3">
              <p><strong>Why it matters:</strong> {whyItMatters}</p>
              <p className="text-gray-700 italic"><strong>Why it matches you ({creator.audience}):</strong> {whyItMatchesUser}</p>
              {activeContent.source_url && (
                <a
                  href={activeContent.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center space-x-1 text-[10px] font-black uppercase bg-white border-2 border-black px-2.5 py-1 rounded-md hover:bg-[#CCFF00] transition-colors mt-1"
                >
                  <span>Read Source Article ({activeContent.source || "Live News"})</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              )}
            </div>
          </div>

          {/* Multi-source Intelligence Panel */}
          <div className="bg-zinc-50 border-2 border-black p-3 rounded-xl flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center space-x-2">
              <span className="text-[10px] font-black uppercase text-gray-600">Category:</span>
              <span className="px-2 py-0.5 bg-black text-white rounded text-[9px] font-black uppercase border border-black">
                {category}
              </span>
            </div>
            <div className="flex flex-wrap gap-1.5 items-center">
              <span className="text-[10px] font-black uppercase text-gray-600">Aggregated Signals:</span>
              {sourcesBadges.map((src: string) => {
                const badgeColors: any = {
                  "Google Trends": "bg-blue-100 text-blue-800 border-blue-400",
                  "Reddit": "bg-orange-100 text-orange-800 border-orange-400",
                  "YouTube": "bg-red-100 text-red-800 border-red-400",
                  "X": "bg-zinc-100 text-zinc-900 border-zinc-400",
                  "LinkedIn": "bg-indigo-100 text-indigo-800 border-indigo-400",
                  "News": "bg-emerald-100 text-emerald-800 border-emerald-400"
                };
                const colors = badgeColors[src] || "bg-zinc-100 text-zinc-800 border-black";
                return (
                  <span key={src} className={`px-2 py-0.5 rounded text-[9px] font-black uppercase border-2 ${colors}`}>
                    {src}
                  </span>
                );
              })}
            </div>
          </div>

          {/* Row 2 Grid: AI Viral Predictor & Heat Meter */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            
            {/* Widget 2: AI VIRAL PREDICTOR */}
            <div className="bg-white border-4 border-black p-4 rounded-xl neo-shadow flex flex-col justify-between relative overflow-hidden">
              <div className="absolute top-2 right-2 animate-pulse">
                <Zap className="w-5 h-5 text-orange-500 fill-orange-500" />
              </div>
              <h3 className="text-xs font-black uppercase text-black border-b-2 border-black pb-1.5 mb-3 flex items-center space-x-1.5">
                <TrendingUp className="w-3.5 h-3.5 text-black" />
                <span>AI Viral Predictor</span>
              </h3>
              
              <div className="flex items-center space-x-4">
                <div className="bg-[#CCFF00] border-2 border-black rounded-lg p-2.5 text-center min-w-[90px] neo-shadow">
                  <span className="text-[8px] font-black text-black uppercase block leading-none">Virality</span>
                  <span className="text-3xl font-black text-black tracking-tighter">{viralityScore}%</span>
                </div>
                <div className="space-y-1 text-xs">
                  <p className="font-bold text-gray-800">
                    Freshness: <span className="font-black text-black">{freshnessScore}/100</span>
                  </p>
                  <p className="font-bold text-gray-800">
                    Saturation Risk:{" "}
                    <span className={`px-2 py-0.5 rounded font-black text-[10px] uppercase border border-black ${
                      viralPredictor.saturation_risk.toLowerCase() === "low" 
                        ? "bg-emerald-100 text-emerald-800" 
                        : "bg-amber-100 text-amber-800"
                    }`}>
                      {viralPredictor.saturation_risk}
                    </span>
                  </p>
                  <p className="font-bold text-gray-800">
                    Growth Window: <span className="font-black text-black">{estimatedGrowthWindow}</span>
                  </p>
                </div>
              </div>
            </div>
 
            {/* Widget 3: TREND HEAT METER */}
            <div className="bg-white border-4 border-black p-4 rounded-xl neo-shadow flex flex-col justify-between">
              <h3 className="text-xs font-black uppercase text-black border-b-2 border-black pb-1.5 mb-3 flex items-center space-x-1.5">
                <Flame className="w-3.5 h-3.5 text-red-500 fill-red-500" />
                <span>Trend Heat Meter</span>
              </h3>
              
              <div className="space-y-2">
                <div className="flex justify-between items-center text-[9px] font-black uppercase text-gray-500">
                  <span>Cold ❄️</span>
                  <span>Rising 📈</span>
                  <span>Hot 🔥</span>
                  <span>Viral 🚀</span>
                </div>
                <div className="w-full h-5 bg-zinc-100 border-2 border-black rounded-md flex overflow-hidden p-0.5">
                  <div className={`h-full border-r border-black rounded-l transition-all duration-300 ${
                    heatMeter === "Cold" || heatMeter === "Rising" || heatMeter === "Hot" || heatMeter === "Viral"
                      ? "bg-blue-300 w-1/4" : "bg-zinc-200 w-1/4"
                  }`} />
                  <div className={`h-full border-r border-black transition-all duration-300 ${
                    heatMeter === "Rising" || heatMeter === "Hot" || heatMeter === "Viral"
                      ? "bg-yellow-300 w-1/4" : "bg-zinc-200 w-1/4"
                  }`} />
                  <div className={`h-full border-r border-black transition-all duration-300 ${
                    heatMeter === "Hot" || heatMeter === "Viral"
                      ? "bg-orange-400 w-1/4" : "bg-zinc-200 w-1/4"
                  }`} />
                  <div className={`h-full rounded-r transition-all duration-300 ${
                    heatMeter === "Viral"
                      ? "bg-rose-500 w-1/4 animate-pulse" : "bg-zinc-200 w-1/4"
                  }`} />
                </div>
                <div className="text-[10px] font-black text-center text-black uppercase">
                  Heat: <span className="underline decoration-2 decoration-[#CCFF00]">{trendHeat}</span>
                </div>
              </div>
            </div>

          </div>

          {/* Row 3 Grid: Opportunity Score & Revenue/Gap Analysis */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            
            {/* Widget 4: OPPORTUNITY SCORE */}
            <div className="bg-white border-4 border-black p-4 rounded-xl neo-shadow flex flex-col justify-between">
              <div>
                <span className="text-xs font-black uppercase text-black block mb-1">
                  OPPORTUNITY SCORE
                </span>
                <div className="flex items-baseline space-x-1 border-b-2 border-black/20 pb-2">
                  <span className="text-5xl font-black text-black">{opportunityScore}</span>
                  <span className="text-sm font-black text-black">/ 100</span>
                </div>
              </div>
              
              <div className="space-y-1 mt-2 text-[9px] font-bold text-gray-800">
                <div className="flex justify-between items-center">
                  <span>Niche Match (40%):</span>
                  <span className="font-black text-black">{activeTrend.scores_breakdown?.niche_match || 100}%</span>
                </div>
                <div className="w-full bg-zinc-100 h-1 rounded-full overflow-hidden border border-black/5">
                  <div className="bg-black h-full" style={{ width: `${activeTrend.scores_breakdown?.niche_match || 100}%` }} />
                </div>

                <div className="flex justify-between items-center">
                  <span>Audience Match (20%):</span>
                  <span className="font-black text-black">{activeTrend.scores_breakdown?.audience_match || 85}%</span>
                </div>
                <div className="w-full bg-zinc-100 h-1 rounded-full overflow-hidden border border-black/5">
                  <div className="bg-black h-full" style={{ width: `${activeTrend.scores_breakdown?.audience_match || 85}%` }} />
                </div>

                <div className="flex justify-between items-center">
                  <span>Growth Rate (15%):</span>
                  <span className="font-black text-black">{activeTrend.scores_breakdown?.search_growth || 80}%</span>
                </div>
                <div className="w-full bg-zinc-100 h-1 rounded-full overflow-hidden border border-black/5">
                  <div className="bg-black h-full" style={{ width: `${activeTrend.scores_breakdown?.search_growth || 80}%` }} />
                </div>

                <div className="flex justify-between items-center">
                  <span>Freshness Score (10%):</span>
                  <span className="font-black text-black">{activeTrend.scores_breakdown?.freshness || 80}%</span>
                </div>
                <div className="w-full bg-zinc-100 h-1 rounded-full overflow-hidden border border-black/5">
                  <div className="bg-black h-full" style={{ width: `${activeTrend.scores_breakdown?.freshness || 80}%` }} />
                </div>

                <div className="flex justify-between items-center">
                  <span>Platform Match (10%):</span>
                  <span className="font-black text-black">{activeTrend.scores_breakdown?.engagement_growth || 80}%</span>
                </div>
                <div className="w-full bg-zinc-100 h-1 rounded-full overflow-hidden border border-black/5">
                  <div className="bg-black h-full" style={{ width: `${activeTrend.scores_breakdown?.engagement_growth || 80}%` }} />
                </div>

                <div className="flex justify-between items-center">
                  <span>Country Relevance (5%):</span>
                  <span className="font-black text-black">{activeTrend.scores_breakdown?.monetization_potential || 85}%</span>
                </div>
                <div className="w-full bg-zinc-100 h-1 rounded-full overflow-hidden border border-black/5">
                  <div className="bg-black h-full" style={{ width: `${activeTrend.scores_breakdown?.monetization_potential || 85}%` }} />
                </div>

                <div className="flex justify-between items-center border-t border-black/10 pt-1 mt-1">
                  <span>Competition level (Penalty):</span>
                  <span className="font-black text-red-600">{competitionScore}%</span>
                </div>
                <div className="w-full bg-zinc-100 h-1 rounded-full overflow-hidden border border-black/5">
                  <div className="bg-red-500 h-full" style={{ width: `${competitionScore}%` }} />
                </div>
              </div>
            </div>

            {/* Widget 5: REVENUE POTENTIAL & COMP GAPS */}
            <div className="bg-white border-4 border-black p-4 rounded-xl neo-shadow flex flex-col justify-between">
              <h3 className="text-xs font-black uppercase text-black border-b-2 border-black/20 pb-1.5 mb-2">
                Revenue & Gap Scarcity
              </h3>
              
              <div className="space-y-3">
                <div className="flex items-center space-x-2">
                  <div className="bg-black text-white p-1 rounded-md border border-black">
                    <DollarSign className="w-4 h-4 text-[#CCFF00]" />
                  </div>
                  <div>
                    <span className="text-[8px] font-black uppercase text-gray-700 block">Revenue Potential</span>
                    <span className="text-xs font-black text-black uppercase">{revenuePotential}</span>
                  </div>
                </div>

                <div className="bg-zinc-50 border-2 border-black p-2.5 rounded-lg text-[10px] font-bold text-black space-y-1.5">
                  <div className="flex items-center space-x-1.5">
                    <Award className="w-3.5 h-3.5 text-black shrink-0" />
                    <span>{competitorGap}</span>
                  </div>
                  <div className="flex items-center space-x-1.5 border-t border-black/10 pt-1.5">
                    <span className="relative flex h-2.5 w-2.5 shrink-0">
                      <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                      <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-red-500"></span>
                    </span>
                    <span className="font-extrabold">{smartAlert}</span>
                  </div>
                </div>
              </div>
            </div>

          </div>

          {/* Widget 6: CREATOR GROWTH ASSISTANT */}
          <div className="bg-[#FFC8D6] border-4 border-black p-4 rounded-xl neo-shadow">
            <h3 className="text-xs font-black uppercase text-black border-b-2 border-black/20 pb-1.5 mb-3 flex items-center space-x-1.5">
              <HelpCircle className="w-4 h-4 text-black" />
              <span>Creator Growth Assistant</span>
            </h3>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs font-semibold text-gray-800">
              <div className="bg-white border-2 border-black p-2.5 rounded-lg">
                <span className="text-[9px] font-black uppercase text-gray-500 block mb-1">Content Angle</span>
                <p className="leading-tight text-black font-black">{bestContentAngle}</p>
              </div>
              <div className="bg-white border-2 border-black p-2.5 rounded-lg">
                <span className="text-[9px] font-black uppercase text-gray-500 block mb-1">Hook Angle</span>
                <p className="leading-tight text-black italic">"{growthAssistant.hook}"</p>
              </div>
              <div className="bg-white border-2 border-black p-2.5 rounded-lg">
                <span className="text-[9px] font-black uppercase text-gray-500 block mb-1">Call To Action</span>
                <p className="leading-tight text-black font-extrabold">{growthAssistant.cta}</p>
              </div>
            </div>
            
            <div className="mt-3 flex flex-wrap items-center gap-1.5">
              <span className="text-[9px] font-black uppercase text-gray-600">Suggested Hashtags:</span>
              {suggestedHashtags.map((tag: string) => (
                <span 
                  key={tag} 
                  onClick={() => copyToClipboard(tag)}
                  className="bg-white text-black text-[9px] font-black px-2 py-0.5 rounded border border-black hover:bg-zinc-100 cursor-pointer"
                >
                  {tag}
                </span>
              ))}
            </div>
          </div>

          {/* Dynamic Content Details Drawer */}
          <div className="bg-white border-4 border-black rounded-xl p-4 neo-shadow space-y-3">
            <div className="flex flex-wrap items-center justify-between border-b-2 border-black pb-1.5 gap-2">
              <span className="text-xs font-black uppercase text-black">Generated Content Playbook</span>
              <div className="flex items-center space-x-1">
                <button
                  onClick={() => setActiveTab("linkedin")}
                  className={`p-1.5 border-2 border-black rounded ${activeTab === "linkedin" ? theme.bg : "bg-zinc-50"}`}
                  title="LinkedIn Post"
                >
                  <Linkedin className="w-3.5 h-3.5 text-black" />
                </button>
                <button
                  onClick={() => setActiveTab("instagram")}
                  className={`p-1.5 border-2 border-black rounded ${activeTab === "instagram" ? theme.bg : "bg-zinc-50"}`}
                  title="Instagram Reel Idea"
                >
                  <Instagram className="w-3.5 h-3.5 text-black" />
                </button>
                <button
                  onClick={() => setActiveTab("youtube")}
                  className={`p-1.5 border-2 border-black rounded ${activeTab === "youtube" ? theme.bg : "bg-zinc-50"}`}
                  title="YouTube Video Idea"
                >
                  <Tv className="w-3.5 h-3.5 text-black" />
                </button>
                <button
                  onClick={() => setActiveTab("twitter")}
                  className={`p-1.5 border-2 border-black rounded ${activeTab === "twitter" ? theme.bg : "bg-zinc-50"}`}
                  title="X/Twitter Thread Hook"
                >
                  <Twitter className="w-3.5 h-3.5 text-black" />
                </button>
                <button
                  onClick={() => setActiveTab("sponsorships")}
                  className={`p-1.5 border-2 border-black rounded ${activeTab === "sponsorships" ? theme.bg : "bg-zinc-50"}`}
                  title="Sponsorship & Monetization"
                >
                  <Briefcase className="w-3.5 h-3.5 text-black" />
                </button>
              </div>
            </div>

            {/* Tab Copy Viewer */}
            <div className="text-xs font-semibold text-gray-800 leading-relaxed bg-zinc-50 border-2 border-black p-3.5 rounded-lg max-h-[160px] overflow-y-auto">
              {activeTab === "linkedin" && (
                <div className="space-y-1">
                  <span className="text-[9px] font-black uppercase text-purple-600 block">LinkedIn Post</span>
                  <p className="whitespace-pre-line font-medium text-black border-l-4 border-purple-500 pl-3">
                    {activeContent.linkedin?.post || "Generating LinkedIn post..."}
                  </p>
                </div>
              )}

              {activeTab === "youtube" && (
                <div className="space-y-2">
                  <span className="text-[9px] font-black uppercase text-blue-600 block">YouTube Video Idea</span>
                  <div className="border-l-4 border-blue-500 pl-3 space-y-1">
                    <p className="font-extrabold text-black">
                      Title: {activeContent.youtube?.title || "Video Title"}
                    </p>
                    <p><strong className="font-black text-black">Concept:</strong> {activeContent.youtube?.concept || "Video Concept..."}</p>
                    <p><strong className="font-black text-black">Thumbnail:</strong> {activeContent.youtube?.thumbnail || "Thumbnail idea..."}</p>
                  </div>
                </div>
              )}

              {activeTab === "instagram" && (
                <div className="space-y-2">
                  <span className="text-[9px] font-black uppercase text-rose-500 block">Instagram Reel Idea</span>
                  <div className="border-l-4 border-rose-500 pl-3 space-y-1">
                    <p className="font-extrabold text-black">Concept: {activeContent.instagram?.concept || "Reel idea"}</p>
                    <p className="whitespace-pre-line font-mono bg-white p-2 border border-zinc-200 rounded text-[10px] text-black">
                      {activeContent.instagram?.script || "Reel Script..."}
                    </p>
                    <p><strong className="font-black text-black">Caption:</strong> {activeContent.instagram?.caption || "Caption..."}</p>
                  </div>
                </div>
              )}

              {activeTab === "twitter" && (
                <div className="space-y-2">
                  <span className="text-[9px] font-black uppercase text-amber-600 block">X Thread Hook</span>
                  <div className="border-l-4 border-amber-500 pl-3 space-y-1">
                    <p className="font-black text-black pr-12 italic">
                      "{(activeContent.twitter?.thread || [])[0] || "Hook tweet..."}"
                    </p>
                    {(activeContent.twitter?.thread || []).slice(1).map((tweet: string, tIdx: number) => (
                      <p key={tIdx} className="text-gray-500 font-medium text-[10px] pl-2 border-l border-zinc-300">
                        Tweet {tIdx + 2}: {tweet}
                      </p>
                    ))}
                  </div>
                </div>
              )}

              {activeTab === "sponsorships" && (
                <div className="space-y-3.5">
                  <div>
                    <span className="text-[9px] font-black uppercase text-emerald-600 block mb-1">Potential Brand Partners</span>
                    <div className="flex flex-wrap gap-1.5">
                      {brandPartners.map((brand: string) => (
                        <span key={brand} className="bg-white border border-black px-2 py-0.5 rounded font-black text-black text-[9px] uppercase">
                          {brand}
                        </span>
                      ))}
                    </div>
                  </div>
                  
                  <div>
                    <span className="text-[9px] font-black uppercase text-blue-600 block mb-1">Affiliate Opportunities</span>
                    <ul className="list-disc pl-4 space-y-1 text-black font-bold text-[10px]">
                      {affiliateOpportunities.map((op: string, idx: number) => (
                        <li key={idx}>{op}</li>
                      ))}
                    </ul>
                  </div>

                  <div>
                    <span className="text-[9px] font-black uppercase text-purple-600 block mb-1">Monetization Ideas</span>
                    <ul className="list-disc pl-4 space-y-1 text-black font-bold text-[10px]">
                      {monetizationIdeas.map((idea: string, idx: number) => (
                        <li key={idx}>{idea}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}
            </div>

            <div className="flex justify-between items-center text-[10px] font-bold text-gray-600">
              <span>⏰ Best Posting Time: {bestPostingTime} on {bestPlatform}</span>
              <button
                onClick={() => {
                  let text = "";
                  if (activeTab === "linkedin") text = activeContent.linkedin?.post;
                  else if (activeTab === "youtube") text = activeContent.youtube?.title + "\n\n" + activeContent.youtube?.concept;
                  else if (activeTab === "instagram") text = activeContent.instagram?.script;
                  else if (activeTab === "twitter") text = activeContent.twitter?.thread.join("\n\n");
                  else text = brandPartners.join(", ") + "\n\nAffiliate: " + affiliateOpportunities.join(", ");
                  copyToClipboard(text);
                }}
                className="flex items-center space-x-1 text-black font-black uppercase underline hover:text-indigo-600 cursor-pointer"
              >
                {copiedText ? (
                  <>
                    <Check className="w-3 h-3 text-emerald-600" />
                    <span>Copied!</span>
                  </>
                ) : (
                  <span>Copy Content</span>
                )}
              </button>
            </div>
          </div>
          
          {/* Widget 7: Today's Live Daily News Across All Quick Topics */}
          <div className="bg-white border-4 border-black rounded-xl p-4 neo-shadow space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b-2 border-black pb-2">
              <div className="flex items-center space-x-2">
                <Newspaper className="w-4 h-4 text-black" />
                <span className="text-xs font-black uppercase text-black">
                  Today&apos;s Live Daily News (All Quick Topics)
                </span>
                {newsUpdatedAt && (
                  <span className="bg-[#CCFF00] border border-black text-[9px] font-black px-2 py-0.5 rounded uppercase">
                    {newsUpdatedAt}
                  </span>
                )}
              </div>
              <button
                onClick={() => loadDailyNews(creator.country || "India", true)}
                disabled={newsLoading}
                className="px-2.5 py-1 bg-[#FFF066] border-2 border-black rounded-lg text-[10px] font-black uppercase flex items-center space-x-1 neo-btn cursor-pointer"
              >
                <RefreshCw className={`w-3 h-3 ${newsLoading ? "animate-spin" : ""}`} />
                <span>{newsLoading ? "Updating..." : "Refresh Live News"}</span>
              </button>
            </div>

            <div className="flex flex-wrap gap-1.5">
              {["All", "Technology", "AI", "Marketing", "Startups", "Finance", "Fitness", "Education", "Entertainment", "Lifestyle", "Politics", "Sports"].map((topic) => (
                <button
                  key={topic}
                  onClick={() => setNewsTopicFilter(topic)}
                  className={`px-2 py-1 rounded border-2 border-black text-[9px] font-black uppercase cursor-pointer transition-colors ${
                    newsTopicFilter === topic ? "bg-black text-[#CCFF00]" : "bg-zinc-50 text-black hover:bg-zinc-100"
                  }`}
                >
                  {topic}
                </button>
              ))}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 max-h-[280px] overflow-y-auto pr-1">
              {newsLoading && dailyNews.length === 0 ? (
                <div className="col-span-full text-center py-6 text-xs font-bold text-gray-500">
                  Fetching live today&apos;s news across all 11 quick topics...
                </div>
              ) : newsError && dailyNews.length === 0 ? (
                <div className="col-span-full text-center py-6 text-xs font-bold text-red-600">
                  {newsError}
                </div>
              ) : dailyNews.filter((item) => newsTopicFilter === "All" || item.niche === newsTopicFilter).length === 0 ? (
                <div className="col-span-full text-center py-6 text-xs font-bold text-gray-500">
                  No articles available for {newsTopicFilter}. Click Refresh Live News to fetch latest updates.
                </div>
              ) : (
                dailyNews
                  .filter((item) => newsTopicFilter === "All" || item.niche === newsTopicFilter)
                  .slice(0, 12)
                  .map((item, idx) => (
                    <div key={`${item.niche}-${idx}`} className="bg-zinc-50 border-2 border-black rounded-lg p-3 flex flex-col justify-between space-y-2">
                      <div className="space-y-1">
                        <div className="flex items-center justify-between gap-2">
                          <span className={`px-2 py-0.5 rounded border border-black text-[8px] font-black uppercase ${(NICHE_THEMES[item.niche] || NICHE_THEMES["Technology"]).bg}`}>
                            {item.niche}
                          </span>
                          <span className="text-[9px] font-bold text-gray-500">{item.display_time}</span>
                        </div>
                        <p className="text-xs font-black text-black leading-snug line-clamp-2">{item.title}</p>
                        <p className="text-[10px] font-medium text-gray-600 line-clamp-2">{item.snippet}</p>
                      </div>
                      <div className="flex items-center justify-between pt-1 border-t border-black/10">
                        <span className="text-[9px] font-black uppercase text-gray-700">{item.source}</span>
                        <div className="flex items-center space-x-2">
                          {item.niche !== creator.niche && (
                            <button
                              onClick={() => handleQuickNicheSwitch(item.niche)}
                              className="text-[9px] font-black uppercase underline text-purple-700 hover:text-black cursor-pointer"
                            >
                              Scan {item.niche}
                            </button>
                          )}
                          {item.url && (
                            <a
                              href={item.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="inline-flex items-center space-x-0.5 text-[9px] font-black uppercase text-blue-700 hover:underline"
                            >
                              <span>Read</span>
                              <ExternalLink className="w-2.5 h-2.5" />
                            </a>
                          )}
                        </div>
                      </div>
                    </div>
                  ))
              )}
            </div>
          </div>

          {/* Widget 8: Chatbot & Strategy Tasks */}
          <div className="border-t-2 border-black/15 pt-5">
            <InfluvoPanel currentTrend={activeTrend.title} creator={creator} activeModel={llmModel} />
          </div>

          {/* Action Row - Refresh & Email */}
          <div className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <button
                onClick={handleTriggerBrief}
                disabled={scanStep > 0}
                className="py-3 bg-[#FFF066] border-2 border-black font-black uppercase text-xs rounded-lg flex items-center justify-center space-x-2 neo-btn cursor-pointer"
              >
                <RefreshCw className={`w-4 h-4 ${scanStep > 0 ? "animate-spin" : ""}`} />
                <span>Run Daily Scan</span>
              </button>

              <button
                onClick={() => setShowEmailPreview(true)}
                className="py-3 bg-[#FFC8D6] border-2 border-black font-black uppercase text-xs rounded-lg flex items-center justify-center space-x-2 neo-btn cursor-pointer"
              >
                <Mail className="w-4 h-4" />
                <span>Email Preview</span>
              </button>
            </div>
            
            <button
              onClick={handleSendEmailBrief}
              disabled={emailSending}
              className="w-full py-3 bg-[#CCFF00] border-2 border-black font-black uppercase text-xs rounded-lg flex items-center justify-center space-x-2 neo-btn cursor-pointer hover:translate-x-[2px] hover:translate-y-[2px]"
            >
              <Mail className={`w-4 h-4 ${emailSending ? "animate-bounce" : ""}`} />
              <span>{emailSending ? "Sending Brief..." : "Send Daily Intelligence Brief to My Email Now"}</span>
            </button>
          </div>

          {/* Bottom Tag Bar */}
          <div className="bg-black text-[#CCFF00] border-4 border-black p-3.5 rounded-xl text-center font-black text-xs uppercase flex items-center justify-center space-x-2 tracking-widest neo-shadow">
            <span className="w-2.5 h-2.5 rounded-full bg-[#CCFF00] animate-ping" />
            <span>MORNING INTELLIGENCE BRIEF - 8:00 AM</span>
          </div>

        </div>
      </div>

      {/* EMAIL PREVIEW MODAL */}
      {showEmailPreview && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white border-4 border-black w-full max-w-xl rounded-2xl neo-shadow-lg overflow-hidden flex flex-col max-h-[85vh]">
            <div className="bg-[#FFC8D6] border-b-4 border-black p-4 flex items-center justify-between">
              <h3 className="font-black text-black uppercase flex items-center space-x-2">
                <Mail className="w-5 h-5" />
                <span>Daily Email Brief Preview</span>
              </h3>
              <button
                onClick={() => setShowEmailPreview(false)}
                className="font-black uppercase border-2 border-black px-3 py-1 bg-white text-xs rounded neo-btn hover:bg-red-400"
              >
                Close
              </button>
            </div>
            
            <div className="overflow-y-auto flex-1 bg-[#F0EFF4] p-4 flex items-center justify-center">
              <iframe
                src={backendActive && creator ? apiUrl(`/api/briefs/${encodeURIComponent(creator.email)}/html`) : undefined}
                srcDoc={!backendActive || !creator ? `
                  <html>
                    <body style="font-family: sans-serif; background-color: #F0EFF4; margin: 0; padding: 20px;">
                      <div style="max-width: 600px; margin: 0 auto; background-color: #FFFFFF; border: 4px solid #000; border-radius: 16px; box-shadow: 8px 8px 0px #000; overflow: hidden; padding: 30px;">
                        <h1 style="font-size: 28px; font-weight: 800; text-align: center; border-bottom: 4px solid #000; padding-bottom: 10px;">INFLUVO DAILY</h1>
                        <p style="text-align: center; font-weight: bold; color: #555;">Wake Up To Opportunity 🚀</p>
                        <hr style="border: 2px solid #000; margin: 20px 0;"/>
                        
                        <div style="border: 3px solid #000; border-radius: 8px; background-color: #D9F2FF; padding: 15px; margin-bottom: 20px;">
                          <h3 style="margin: 0 0 10px 0;">Trend #1: ${brief.trends[0].title}</h3>
                          <strong>Opportunity Score: ${brief.trends[0].score}/100</strong> | <strong>Growth: +${brief.trends[0].growth}%</strong>
                          <p style="margin-top: 10px; font-size: 13px;"><em>YouTube Idea:</em> ${brief.trends[0].content.youtube?.title}</p>
                        </div>
                        <div style="border: 3px solid #000; border-radius: 8px; background-color: #D6C7FF; padding: 15px; margin-bottom: 20px;">
                          <h3 style="margin: 0 0 10px 0;">Trend #2: ${brief.trends[1].title}</h3>
                          <strong>Opportunity Score: ${brief.trends[1].score}/100</strong> | <strong>Growth: +${brief.trends[1].growth}%</strong>
                          <p style="margin-top: 10px; font-size: 13px;"><em>LinkedIn Post:</em> ${brief.trends[1].content.linkedin?.post.substring(0, 100)}...</p>
                        </div>
                      </div>
                    </body>
                  </html>
                ` : undefined}
                className="w-full h-[500px] border-4 border-black rounded-xl bg-white neo-shadow"
                title="HTML Email Report"
              />
            </div>
          </div>
        </div>
      )}

      {/* HACKATHON DEMO MAGIC LOADING SCREEN OVERLAY */}
      {scanStep > 0 && (
        <div className="fixed inset-0 bg-black/85 backdrop-blur-md flex items-center justify-center p-4 z-50">
          <div className="bg-white border-4 border-black w-full max-w-md rounded-2xl neo-shadow-lg p-6 space-y-6 relative overflow-hidden">
            
            <div className="absolute inset-0 grid-bg opacity-10 pointer-events-none" />
            
            <div className="flex items-center space-x-3 border-b-4 border-black pb-4 relative z-10">
              <div className="bg-[#CCFF00] border-2 border-black p-2 rounded-lg animate-bounce">
                <TrendingUp className="w-6 h-6 text-black" />
              </div>
              <div>
                <h3 className="font-black text-black uppercase tracking-tight text-lg">
                  INFLUVO ENGINE
                </h3>
                <span className="text-[9px] font-black text-gray-500 uppercase tracking-widest block">
                  Trend Intelligence Scan
                </span>
              </div>
            </div>

            {/* Multi-step Loading Steps */}
            <div className="space-y-3.5 relative z-10">
              {[
                { id: 1, text: "Scanning 50+ Sources...", sub: "Reddit, Google Trends, YouTube, Twitter, News feeds" },
                { id: 2, text: "Analyzing 12,000 Signals...", sub: "Filtering based on niche and audience fit" },
                { id: 3, text: "Calculating Opportunity Scores...", sub: "Weighing growth and competition factors" },
                { id: 4, text: "Generating Personalized Content...", sub: "Drafting script copies, sponsors & alerts" }
              ].map((step) => {
                const isCompleted = scanStep > step.id;
                const isActive = scanStep === step.id;
                
                return (
                  <div 
                    key={step.id} 
                    className={`flex items-start space-x-3 p-3 rounded-xl border-2 transition-all duration-300 ${
                      isActive 
                        ? "bg-black text-white border-black scale-102" 
                        : isCompleted 
                        ? "bg-emerald-50 text-emerald-900 border-emerald-400 opacity-90" 
                        : "bg-zinc-50 text-gray-400 border-zinc-200 opacity-60"
                    }`}
                    style={isActive ? { boxShadow: "4px 4px 0px #CCFF00" } : undefined}
                  >
                    <div className="mt-0.5 shrink-0">
                      {isCompleted ? (
                        <div className="bg-emerald-500 border border-black rounded-full p-0.5">
                          <Check className="w-3 h-3 text-white" />
                        </div>
                      ) : isActive ? (
                        <div className="relative flex h-4 w-4 items-center justify-center">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#CCFF00] opacity-75"></span>
                          <RefreshCw className="w-4 h-4 text-[#CCFF00] animate-spin relative z-10" />
                        </div>
                      ) : (
                        <div className="w-4 h-4 rounded-full border-2 border-gray-300 flex items-center justify-center font-bold text-[9px]">
                          {step.id}
                        </div>
                      )}
                    </div>
                    <div>
                      <p className="text-xs font-black uppercase tracking-tight">{step.text}</p>
                      <p className={`text-[9px] font-medium leading-tight ${isActive ? "text-[#CCFF00]" : isCompleted ? "text-emerald-700" : "text-gray-400"}`}>
                        {step.sub}
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Neo-brutalist Progress Bar */}
            <div className="w-full bg-zinc-200 border-2 border-black rounded-full h-4 overflow-hidden relative z-10">
              <div 
                className="bg-[#CCFF00] h-full border-r-2 border-black transition-all duration-300 ease-out" 
                style={{ width: `${(scanStep / 4) * 100}%` }}
              />
            </div>

          </div>
        </div>
      )}

    </div>
  );
}
