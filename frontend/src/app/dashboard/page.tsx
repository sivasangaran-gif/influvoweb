"use client";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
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
  DollarSign
} from "lucide-react";

// Mock Fallback Brief Data for seamless offline demo
const OFFLINE_MOCK_BRIEF = {
  brief_date: "2026-06-18",
  creator: {
    name: "Demo Creator",
    email: "demo@influvo.ai",
    niche: "Technology",
    platform: "LinkedIn",
    audience: "Students",
    country: "India"
  },
  trends: [
    {
      trend_id: "mock_t1",
      title: "Vibe coding: building apps entirely with AI chat prompts",
      score: 91,
      growth: 340,
      content: {
        youtube: {
          title: "I Built an App in 10 Minutes with ONLY Chat Prompts! (Vibe Coding)",
          concept: "Showcase the raw power of building apps purely via AI chat windows without writing a single line of code. Perfect for non-technical viewers.",
          thumbnail: "Split screen: left shows a coding editor crossed out, right shows a chat window with a progress bar and '+340% Growth' text. Heading: 'NO CODE!'"
        },
        instagram: {
          concept: "Show a fast-paced time-lapse of building a website via AI prompts with text overlays: 'Is coding dead?'",
          script: "[0:00 - 0:03] (Hook - typing on screen: 'Stop learning programming syntax.')\nSeriously, with the rise of Vibe Coding, you can just describe your idea in plain English and let the AI compile it.\n[0:03 - 0:10] (Show Cursor or Claude building a clean landing page)\nWatch this complete SaaS app build in real-time.\n[0:10 - 0:15] (CTA)\nComment 'VIBE' below and I'll send you the exact prompts I used!",
          caption: "🚀 Coding is shifting from writing syntax to directing systems. If you're a student, focus on system architecture and problem-solving, not memorizing lines of code.",
          hashtags: ["#vibecoding", "#aitools", "#softwareengineering", "#productivity", "#nocode"]
        },
        linkedin: {
          post: "The era of the 'Vibe Coder' has arrived.\n\nYesterday, a developer built and deployed a fully functional SaaS application in 15 minutes.\n\nHow? By typing plain English prompts and letting LLMs orchestrate the code.\n\nHere's what this means for software engineering:\n\n1. The barrier to entry has plummeted. Idea execution is now free.\n2. Developers are shifting from builders to directors.\n3. Understanding system architecture is 10x more valuable than syntax.\n\nIs this the end of traditional programming, or just the next level of abstraction?\n\n#softwaredevelopment #artificialintelligence #creatoreconomy #futureofwork"
        },
        twitter: {
          thread: [
            "1/ 'Vibe Coding' is trending +340% on Google searches this week. Here is why software engineers should pay attention. 🧵",
            "2/ Instead of writing syntax, builders are using AI to orchestrate whole codebases. The focus has shifted from 'how to write' to 'what to solve'.",
            "3/ If you are starting out, focus on learning architecture, databases, and prompt constraints. That's where the leverage is."
          ]
        },
        brand_category: "Cursor AI editor, hosting providers, AI SaaS courses",
        posting_time: "8:00 PM"
      }
    },
    {
      trend_id: "mock_t2",
      title: "AI Agents for student homework and research",
      score: 88,
      growth: 90,
      content: {
        youtube: {
          title: "5 AI Agents Every Student Must Use in 2026 (Save 20 Hours/Week)",
          concept: "Demonstrate 5 autonomous agents that can summarize 50-page research PDFs, draft study outlines, and create practice exams.",
          thumbnail: "A student relaxing with a laptop on their lap, and 5 colorful bot icons floating around them. Large text: 'STUDY LESS!' in neon lime."
        },
        instagram: {
          concept: "Show the screen of an AI agent compiling a summary of a textbook chapter with a voiceover: 'Students are sleeping on this.'",
          script: "[0:00 - 0:03] (Hook: 'This AI does your homework better than you.')\nDon't just copy-paste from ChatGPT. Use autonomous research agents that read whole databases and verify citations.\n[0:03 - 0:10] (Walkthrough of NotebookLM or a custom PDF researcher agent)\nIt literally creates a podcast and flashcards from your syllabus.\n[0:10 - 0:15] (CTA)\nFollow for daily AI study secrets!",
          caption: "📚 Don't work harder, work smarter. AI agents are the ultimate study assistants. What's your biggest academic bottleneck?",
          hashtags: ["#aiagents", "#studentlife", "#studyhacks", "#notebooklm", "#productivity"]
        },
        linkedin: {
          post: "AI in education is moving past the chatbot.\n\nStudents aren't just prompting ChatGPT for essay help anymore. They are deploying autonomous agents.\n\nThese agents:\n- Fetch papers across Google Scholar.\n- Extract data and compile lit reviews.\n- Generate self-assessment tests based on syllabus files.\n\nThe educational system needs to adapt to evaluating deep critical thinking rather than simple regurgitation.\n\n#education #edtech #artificialintelligence #futureoflearning"
        },
        twitter: {
          thread: [
            "1/ Students are replacing standard search with autonomous research agents. Here are the top tools they are using to automate study workflows. 👇",
            "2/ NotebookLM turns notes into interactive audio briefs. Perplexity Pro searches scientific databases in real-time. Consensus finds verified academic citations.",
            "3/ The students using these tools are saving hours. The key is using them to synthesize, not just shortcut."
          ]
        },
        brand_category: "Productivity Apps, Note-taking software, E-learning tools",
        posting_time: "12:30 PM"
      }
    },
    {
      trend_id: "mock_t3",
      title: "Micro-SaaS ideas that can be built in a single weekend",
      score: 86,
      growth: 145,
      content: {
        youtube: {
          title: "How I Built a $2k/Month SaaS in 48 Hours Using AI",
          concept: "A step-by-step case study showing how to pick a micro-problem, prompt the UI code, and deploy to Vercel in a single weekend.",
          thumbnail: "A laptop displaying a Stripe checkout dashboard ($2,140 MRR) with a neon yellow '48 HRS' pill tag. Headline: 'NO CODE SAAS!'"
        },
        instagram: {
          concept: "Show the growth curve of a micro-SaaS product with text overlay: 'SaaS in a weekend is real.'",
          script: "[0:00 - 0:03] (Hook: 'You don't need coding skills or funding to start a SaaS.')\nWith v0 and Cursor, you can build, launch, and monetize a micro-product in 48 hours.\n[0:03 - 0:10] (Show shipping screen on Vercel and Stripe setup)\nHere's how I did it over a weekend.\n[0:10 - 0:15] (CTA)\nLink in bio for my micro-SaaS playbook!",
          caption: "💡 The barrier to shipping software has dropped to zero. Stop planning and start launching. What SaaS are you building?",
          hashtags: ["#microsaas", "#solofounder", "#bootstrapping", "#indiehackers", "#sidehustle"]
        },
        linkedin: {
          post: "Building a SaaS is no longer a six-month process.\n\nWith AI code generators and instant hosting platforms, the timeline from idea to production has collapsed into 48 hours.\n\nThe competitive advantage is no longer 'how well you write code'.\n\nIt is:\n- How fast you identify a specific user pain point.\n- How cleanly you design the user experience.\n- How aggressively you market and distribute.\n\nIf you can ship in a weekend, you can validate in a week.\n\n#entrepreneurship #saas #indiehackers #nocode #startups"
        },
        twitter: {
          thread: [
            "1/ Build and launch a SaaS in 48 hours. Here is the exact tech stack solo founders are using in 2026 to hit $2,000/mo MRR. 🧵",
            "2/ UI Design: v0 by Vercel. Code compilation: Cursor editor. Database: Supabase. Payments: Stripe. Hosting: Vercel. Zero upfront costs.",
            "3/ Focus on niche B2B tools (e.g. PDF parser for real estate agents). Solve one specific problem and share it on Reddit."
          ]
        },
        brand_category: "No-code Builders, Stripe, Cloud Hosting Providers",
        posting_time: "7:30 PM"
      }
    }
  ]
};

export default function Dashboard() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [backendActive, setBackendActive] = useState(false);
  const [creator, setCreator] = useState<any>(null);
  
  // Brief details
  const [brief, setBrief] = useState<any>(OFFLINE_MOCK_BRIEF);
  const [activeTrendIdx, setActiveTrendIdx] = useState(0);
  const [activeTab, setActiveTab] = useState<"youtube" | "linkedin" | "instagram" | "twitter">("linkedin");
  const [copiedText, setCopiedText] = useState(false);
  const [showEmailPreview, setShowEmailPreview] = useState(false);

  // Load creator data from localstorage on mount
  useEffect(() => {
    // 1. Detect if API backend is alive
    fetch("http://localhost:8000/api/health")
      .then((res) => {
        if (res.ok) setBackendActive(true);
      })
      .catch(() => setBackendActive(false));

    // 2. Fetch stored profile
    const stored = localStorage.getItem("influvo_creator");
    if (!stored) {
      // If no creator setup, send back to home
      router.push("/");
      return;
    }
    
    const parsedCreator = JSON.parse(stored);
    setCreator(parsedCreator);

    // 3. Load daily brief
    loadCreatorBrief(parsedCreator);
  }, []);

  const loadCreatorBrief = async (creatorProfile: any) => {
    setLoading(true);
    let loaded = false;
    
    // Attempt backend fetch
    try {
      const briefResponse = await fetch(`http://localhost:8000/api/briefs/${creatorProfile.email}`);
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
      // Offline fallback: dynamically configure based on niche selection
      let templateTrends = [...OFFLINE_MOCK_BRIEF.trends];
      const nicheVal = creatorProfile.niche;
      
      if (nicheVal === "Marketing") {
        templateTrends = [
          {
            trend_id: "m_t1",
            title: "TikTok Search Engine Optimization (SEO) strategies",
            score: 89,
            growth: 110,
            content: {
              youtube: {
                title: "TikTok SEO Blueprint: Rank #1 on TikTok Search in 24 Hours",
                concept: "Show how the search bar on TikTok is replacing Google for Gen Z. Walkthrough tag optimizations and captions.",
                thumbnail: "TikTok search bar at the top, showing 'TikTok SEO' in bold. A green rocket blasting off in the background. Tag: '+110% Search'"
              },
              instagram: {
                concept: "Quick screens showing how typing a keyword on TikTok suggests tags, explaining how to capitalize on this.",
                script: "[0:00 - 0:03] (Hook: 'Stop tagging #fyp. It does nothing.')\nInstead, optimize your captions for search keywords. That's how you get passive views for months.\n[0:03 - 0:10] (Show TikTok search suggestions)\nType your niche and copy these suggested long-tail phrases.\n[0:10 - 0:15] (CTA)\nFollow for more SEO hacks!",
                caption: "📈 TikTok SEO is the highest leverage strategy for creators right now. Get your videos discovered by search queries, not just the algorithm.",
                hashtags: ["#tiktokseo", "#marketingtips", "#growthhacking", "#socialmediamarketing", "#creator"]
              },
              linkedin: {
                post: "TikTok is officially a search engine.\n\nOver 40% of Gen Z now search on TikTok instead of Google when looking for local spots, products, or how-to guides.\n\nWhat does this mean for digital marketing?\n\n1. Keyword research is migrating to social video.\n2. Audio transcripts are parsed for SEO tokens.\n3. Content shelf-life is extending from 24 hours to 6 months.\n\nIf your marketing team isn't treating short-form video as searchable assets, you're missing high-intent traffic.\n\n#marketing #seo #tiktokseo #growthmarketing #branding"
              },
              twitter: {
                thread: [
                  "1/ Gen Z is searching on TikTok instead of Google. Here is how to construct a TikTok SEO strategy to drive passive traffic to your product. 🧵",
                  "2/ Step 1: Use the search bar to find autocomplete suggestions. Step 2: Use those exact words in your spoken audio (TikTok auto-captions read it).",
                  "3/ Step 3: Write a 3-line descriptive caption containing the keywords. Avoid generic hashtags like #viral."
                ]
              },
              brand_category: "TikTok SEO tools, video editors, social media schedulers",
              posting_time: "7:30 PM"
            }
          },
          templateTrends[1],
          templateTrends[2]
        ];
      } else if (nicheVal === "Startups") {
        templateTrends = [
          templateTrends[2], // Micro SaaS
          {
            trend_id: "s_t2",
            title: "Solo founders reaching $10k MRR using AI tools",
            score: 93,
            growth: 125,
            content: {
              youtube: {
                title: "How I Run a $10,000/Month Startup ALONE (Using 5 AI Employees)",
                concept: "Outline the solo-founder stack. Show how to automate sales emails, Customer Support, and blog writing with agents.",
                thumbnail: "A founder sitting at a desk with 5 robotic screens showing 'Support Bot', 'Sales Bot', 'Code Bot'. Headline: '$10k/MO SOLO'"
              },
              instagram: {
                concept: "Show a Stripe dashboard showing $10k MRR with the caption: 'The 1-person unicorn is coming.'",
                script: "[0:00 - 0:03] (Hook: 'You don't need a team to build a startup.')\nAI tools let single founders handle support, marketing, and development alone. Here is the solo-founder blueprint.\n[0:03 - 0:10] (Briefly show a breakdown of Cursor, Make.com, and Chatbots)\nThese tools automate 90% of operations.\n[0:10 - 0:15] (CTA)\nComment 'SOLO' and I'll send you my complete list of tools!",
                caption: "🚀 The leverage of a single entrepreneur has never been higher. Run a full business from your laptop. What's holding you back?",
                hashtags: ["#solofounder", "#indiehackers", "#startup", "#aiagents", "#passiveincome"]
              },
              linkedin: {
                post: "The 1-person $1M company is no longer a myth.\n\nWe are seeing solo founders reach $10k+ MRR in record time, not by hiring teams, but by orchestrating AI employees.\n\nThe cost of building has dropped to zero. The cost of operations is following.\n\nIf you can prompt and connect APIs, you can run a global business. Focus on distribution first, scaling systems second."
              },
              twitter: {
                thread: [
                  "1/ AI has unlocked the era of the solo founder. Here is how single builders are scaling to $10k/month without a single employee. 🧵",
                  "2/ The stack: Dev -> Cursor, Customer Support -> Chatbase, Marketing -> Jasper, Operations -> Make.com. Total monthly spend: under $150.",
                  "3/ If you can prompt and connect APIs, you can run a global business. Focus on distribution first, scaling systems second."
                ]
              },
              brand_category: "No-code databases, Stripe, CRM platforms",
              posting_time: "8:00 AM"
            }
          },
          templateTrends[0]
        ];
      }

      setBrief({
        brief_date: "2026-06-18",
        creator: creatorProfile,
        trends: templateTrends
      });
    }
    setLoading(false);
  };

  const handleTriggerBrief = async () => {
    setLoading(true);
    if (backendActive && creator) {
      try {
        const trigger = await fetch("http://localhost:8000/api/cron/trigger", { method: "POST" });
        if (trigger.ok) {
          setTimeout(async () => {
            const briefResponse = await fetch(`http://localhost:8000/api/briefs/${creator.email}`);
            if (briefResponse.ok) {
              const data = await briefResponse.json();
              if (data.trends) {
                setBrief(data);
                alert("Pipeline ran successfully! Dashboard updated.");
              }
            }
            setLoading(false);
          }, 3000);
        }
      } catch (err) {
        console.error(err);
        setLoading(false);
      }
    } else {
      // Offline mode simulation
      setTimeout(() => {
        const shuffledTrends = brief.trends.map((t: any) => ({
          ...t,
          score: Math.min(99, Math.max(75, t.score + (Math.random() > 0.5 ? 2 : -2))),
          growth: Math.max(10, t.growth + Math.floor((Math.random() * 20) - 10))
        }));
        setBrief({ ...brief, trends: shuffledTrends });
        setLoading(false);
        alert("[SIMULATION] Scraped overnight discussions, scored metrics, and recompiled content scripts!");
      }, 1000);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedText(true);
    setTimeout(() => setCopiedText(false), 2000);
  };

  if (!creator) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-zinc-50 font-sans">
        <div className="flex flex-col items-center space-y-4">
          <div className="w-12 h-12 border-4 border-black border-t-neon-lime rounded-full animate-spin" />
          <p className="font-black text-sm uppercase">LOADING PROFILE...</p>
        </div>
      </div>
    );
  }

  const activeTrend = brief?.trends?.[activeTrendIdx] || OFFLINE_MOCK_BRIEF.trends[0];
  const activeContent = activeTrend?.content || OFFLINE_MOCK_BRIEF.trends[0].content;

  return (
    <div className="min-h-screen grid-bg py-8 px-4 md:px-8 flex flex-col items-center justify-start relative overflow-hidden font-sans">
      
      {/* Decorative Pastel Background Blobs */}
      <div className="absolute top-[-100px] left-[-100px] w-[350px] h-[350px] rounded-full bg-pastel-pink/30 blur-3xl -z-10" />
      <div className="absolute bottom-[-150px] right-[-100px] w-[450px] h-[450px] rounded-full bg-neon-lime/20 blur-3xl -z-10" />

      {/* Navbar Banner */}
      <div className="max-w-4xl w-full flex items-center justify-between mb-6">
        <button
          onClick={() => router.push("/")}
          className="flex items-center space-x-2 px-3 py-2 bg-white border-2 border-black rounded-lg text-xs font-black uppercase neo-btn cursor-pointer"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Edit Profile</span>
        </button>

        <div className="flex items-center space-x-2 bg-black text-white text-[10px] font-black px-4 py-1.5 rounded-full border border-black neo-shadow">
          <span className={`w-2 h-2 rounded-full ${backendActive ? "bg-emerald-400 animate-ping" : "bg-orange-400"}`} />
          <span>{backendActive ? "API CONNECTED" : "OFFLINE DEMO"}</span>
        </div>
      </div>

      {/* MAIN CONTAINER (Brutalist Device Frame - Standalone Widget) */}
      <div className="max-w-xl w-full bg-white border-4 border-black rounded-2xl neo-shadow-lg overflow-hidden flex flex-col relative mb-12">
        
        {/* Top Window Bar */}
        <div className="bg-zinc-100 border-b-4 border-black p-3.5 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <span className="w-3.5 h-3.5 rounded-full bg-red-500 border-2 border-black" />
            <span className="w-3.5 h-3.5 rounded-full bg-yellow-400 border-2 border-black" />
            <span className="w-3.5 h-3.5 rounded-full bg-green-500 border-2 border-black" />
          </div>
          <span className="text-xs font-black tracking-widest text-black uppercase">
            INFLUVO DASHBOARD
          </span>
          <div className="w-3.5 h-3.5 rounded-full bg-zinc-300 border-2 border-black" />
        </div>

        {/* Dashboard Content */}
        <div className="p-5 space-y-5">
          
          {/* Trend Selector Pills */}
          <div className="space-y-2">
            <span className="text-[11px] font-black uppercase text-gray-500 block">Select Trend Analysis Opportunity</span>
            <div className="grid grid-cols-3 gap-2">
              {brief.trends.map((t: any, index: number) => (
                <button
                  key={t.trend_id}
                  onClick={() => setActiveTrendIdx(index)}
                  className={`py-2 px-1 border-2 border-black rounded-lg text-xs font-black uppercase transition-all duration-100 cursor-pointer ${
                    activeTrendIdx === index
                      ? "bg-pastel-purple text-black translate-x-[1px] translate-y-[1px]"
                      : "bg-zinc-50 text-gray-500 hover:bg-zinc-100"
                  }`}
                >
                  Trend #{index + 1}
                </button>
              ))}
            </div>
          </div>

          {/* Widget 1: TOP TREND TODAY */}
          <div className="bg-pastel-blue border-4 border-black p-4 rounded-xl neo-shadow relative overflow-hidden">
            <div className="flex items-center justify-between mb-2">
              <span className="bg-black text-white text-[9px] font-black uppercase py-0.5 px-2 rounded-full border border-black">
                TOP TREND TODAY
              </span>
              <div className="bg-neon-lime border-2 border-black text-[10px] font-black px-2 py-0.5 rounded-full neo-shadow">
                +{activeTrend.growth}% GROWTH
              </div>
            </div>
            <h2 className="text-lg md:text-xl font-black text-black tracking-tight leading-tight">
              {activeTrend.title}
            </h2>
          </div>

          {/* Widgets Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            
            {/* Widget 2: OPPORTUNITY */}
            <div className="bg-pastel-purple border-4 border-black p-4 rounded-xl neo-shadow flex flex-col justify-between">
              <div>
                <span className="text-xs font-black uppercase text-black block mb-1">
                  OPPORTUNITY
                </span>
                <div className="flex items-baseline space-x-1">
                  <span className="text-4xl font-black text-black">{activeTrend.score}</span>
                  <span className="text-sm font-black text-black">/ 100</span>
                </div>
              </div>
              <div className="text-[9px] font-bold text-gray-700 uppercase mt-4">
                High engagement and audience match
              </div>
            </div>

            {/* Widget 3: AI CONTENT PREVIEW TAB BOX */}
            <div className="bg-pastel-yellow border-4 border-black p-4 rounded-xl neo-shadow flex flex-col justify-between">
              <div>
                <span className="text-xs font-black uppercase text-black block mb-1">
                  AI CONTENT GENERATION
                </span>
                <p className="text-[10px] font-bold text-gray-800 leading-tight">
                  Ready-to-post script and concepts optimized for {brief.creator.platform}.
                </p>
              </div>
              <div className="mt-4 bg-black text-white text-[9px] font-black py-1.5 px-3 rounded-md uppercase text-center border-2 border-black neo-shadow-lime">
                Script ready to post
              </div>
            </div>

          </div>

          {/* Widget 4: BRAND MATCH */}
          <div className="bg-pastel-pink border-4 border-black p-4 rounded-xl neo-shadow flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="bg-white border-2 border-black p-1.5 rounded-lg">
                <Layers className="w-4 h-4 text-black" />
              </div>
              <div>
                <span className="text-[10px] font-black uppercase text-gray-600 block">BRAND MATCH</span>
                <p className="text-xs font-black text-black">
                  Suggested sponsor: <span className="underline">{activeContent.brand_category}</span>
                </p>
              </div>
            </div>
            <div className="text-[9px] bg-white border-2 border-black px-2 py-0.5 rounded font-black uppercase text-black">
              MATCH: 92%
            </div>
          </div>

          {/* Dynamic Content Details Drawer */}
          <div className="bg-white border-4 border-black rounded-xl p-4 neo-shadow space-y-3">
            <div className="flex items-center justify-between border-b-2 border-black pb-1.5">
              <span className="text-xs font-black uppercase text-black">Generated Content Details</span>
              <div className="flex items-center space-x-1">
                <button
                  onClick={() => setActiveTab("linkedin")}
                  className={`p-1.5 border-2 border-black rounded ${activeTab === "linkedin" ? "bg-pastel-purple" : "bg-zinc-50"}`}
                  title="LinkedIn"
                >
                  <Linkedin className="w-3.5 h-3.5 text-black" />
                </button>
                <button
                  onClick={() => setActiveTab("youtube")}
                  className={`p-1.5 border-2 border-black rounded ${activeTab === "youtube" ? "bg-pastel-blue" : "bg-zinc-50"}`}
                  title="YouTube"
                >
                  <Tv className="w-3.5 h-3.5 text-black" />
                </button>
                <button
                  onClick={() => setActiveTab("instagram")}
                  className={`p-1.5 border-2 border-black rounded ${activeTab === "instagram" ? "bg-pastel-pink" : "bg-zinc-50"}`}
                  title="Instagram"
                >
                  <Instagram className="w-3.5 h-3.5 text-black" />
                </button>
                <button
                  onClick={() => setActiveTab("twitter")}
                  className={`p-1.5 border-2 border-black rounded ${activeTab === "twitter" ? "bg-pastel-yellow" : "bg-zinc-50"}`}
                  title="X/Twitter Thread"
                >
                  <Twitter className="w-3.5 h-3.5 text-black" />
                </button>
              </div>
            </div>

            {/* Tab Copy Viewer */}
            <div className="text-xs font-semibold text-gray-800 leading-relaxed bg-zinc-50 border-2 border-black p-3.5 rounded-lg max-h-[140px] overflow-y-auto">
              {activeTab === "linkedin" && (
                <div className="space-y-1">
                  <span className="text-[9px] font-black uppercase text-purple-600 block">LinkedIn Copy</span>
                  <p className="whitespace-pre-line font-medium text-black">
                    {activeContent.linkedin.post}
                  </p>
                </div>
              )}

              {activeTab === "youtube" && (
                <div className="space-y-1.5">
                  <span className="text-[9px] font-black uppercase text-blue-600 block">YouTube Details</span>
                  <p className="font-extrabold text-black">
                    Title: {activeContent.youtube.title}
                  </p>
                  <p><strong className="font-black text-black">Concept:</strong> {activeContent.youtube.concept}</p>
                  <p><strong className="font-black text-black">Thumbnail:</strong> {activeContent.youtube.thumbnail}</p>
                </div>
              )}

              {activeTab === "instagram" && (
                <div className="space-y-1.5">
                  <span className="text-[9px] font-black uppercase text-rose-500 block">Instagram Reel Details</span>
                  <p className="font-extrabold text-black">Idea: {activeContent.instagram.concept}</p>
                  <p className="whitespace-pre-line font-mono bg-white p-2 border border-zinc-200 rounded text-[10px] text-black">
                    {activeContent.instagram.script}
                  </p>
                  <p><strong className="font-black text-black">Caption:</strong> {activeContent.instagram.caption}</p>
                  <p className="text-blue-500 font-extrabold">{activeContent.instagram.hashtags.join(" ")}</p>
                </div>
              )}

              {activeTab === "twitter" && (
                <div className="space-y-2.5">
                  <span className="text-[9px] font-black uppercase text-yellow-600 block">X / Twitter Thread Proposal</span>
                  {activeContent.twitter.thread.map((tweet: string, tIdx: number) => (
                    <div key={tIdx} className="bg-white p-2 border border-zinc-200 rounded relative">
                      <span className="absolute right-2 top-1 text-[8px] text-gray-400 font-black">Tweet {tIdx+1}</span>
                      <p className="font-medium text-black pr-12">{tweet}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="flex justify-between items-center text-[10px] font-bold text-gray-600">
              <span>⏰ Post time recommendation: {activeContent.posting_time}</span>
              <button
                onClick={() => {
                  const text = activeTab === "linkedin" 
                    ? activeContent.linkedin.post 
                    : activeTab === "youtube" 
                    ? activeContent.youtube.title 
                    : activeTab === "instagram" 
                    ? activeContent.instagram.script 
                    : activeContent.twitter.thread.join("\n\n");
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
                  <span>Copy content copy</span>
                )}
              </button>
            </div>
          </div>

          {/* Action Row - Refresh & Email */}
          <div className="grid grid-cols-2 gap-3">
            <button
              onClick={handleTriggerBrief}
              disabled={loading}
              className="py-3 bg-pastel-yellow border-2 border-black font-black uppercase text-xs rounded-lg flex items-center justify-center space-x-2 neo-btn cursor-pointer"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
              <span>Run Daily Scan</span>
            </button>

            <button
              onClick={() => setShowEmailPreview(true)}
              className="py-3 bg-pastel-pink border-2 border-black font-black uppercase text-xs rounded-lg flex items-center justify-center space-x-2 neo-btn cursor-pointer"
            >
              <Mail className="w-4 h-4" />
              <span>Email Preview</span>
            </button>
          </div>

          {/* Bottom Tag Bar */}
          <div className="bg-black text-neon-lime border-4 border-black p-3.5 rounded-xl text-center font-black text-xs uppercase flex items-center justify-center space-x-2 tracking-widest neo-shadow">
            <span className="w-2.5 h-2.5 rounded-full bg-neon-lime animate-ping" />
            <span>MORNING INTELLIGENCE BRIEF - 8:00 AM</span>
          </div>

        </div>
      </div>

      {/* EMAIL PREVIEW MODAL */}
      {showEmailPreview && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white border-4 border-black w-full max-w-xl rounded-2xl neo-shadow-lg overflow-hidden flex flex-col max-h-[85vh]">
            <div className="bg-pastel-pink border-b-4 border-black p-4 flex items-center justify-between">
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
                src={backendActive && creator ? `http://localhost:8000/api/briefs/${creator.email}/html` : ""}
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
                          <p style="margin-top: 10px; font-size: 13px;"><em>YouTube Idea:</em> ${brief.trends[0].content.youtube.title}</p>
                        </div>
                        <div style="border: 3px solid #000; border-radius: 8px; background-color: #D6C7FF; padding: 15px; margin-bottom: 20px;">
                          <h3 style="margin: 0 0 10px 0;">Trend #2: ${brief.trends[1].title}</h3>
                          <strong>Opportunity Score: ${brief.trends[1].score}/100</strong> | <strong>Growth: +${brief.trends[1].growth}%</strong>
                          <p style="margin-top: 10px; font-size: 13px;"><em>LinkedIn Post:</em> ${brief.trends[1].content.linkedin.post.substring(0, 100)}...</p>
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

    </div>
  );
}
