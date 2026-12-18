"use client";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { apiUrl } from "@/lib/api";
import { 
  Sparkles, 
  UserPlus, 
  RefreshCw, 
  Layers, 
  Mail,
  DollarSign,
  ArrowRight
} from "lucide-react";

export default function Home() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [backendActive, setBackendActive] = useState(false);
  const [llmModel, setLlmModel] = useState("gemini-3.1-flash-lite");
  const [creator, setCreator] = useState<any>(null);
  
  // Registration Form state
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [niche, setNiche] = useState("Technology");
  const [platform, setPlatform] = useState("LinkedIn");
  const [audience, setAudience] = useState("Students");
  const [country, setCountry] = useState("India");

  // Check if backend API is running locally and check localStorage
  useEffect(() => {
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

    const stored = localStorage.getItem("influvo_creator");
    if (stored) {
      setCreator(JSON.parse(stored));
    }
  }, []);

  // Handle registration
  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name || !email) {
      alert("Please enter both name and email.");
      return;
    }

    setLoading(true);

    const profileData = { name, email, niche, platform, audience, country };

    if (backendActive) {
      try {
        const response = await fetch(apiUrl("/api/register"), {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(profileData)
        });
        if (response.ok) {
          const registeredProfile = await response.json();
          localStorage.setItem("influvo_creator", JSON.stringify(registeredProfile));
          router.push("/dashboard");
        } else {
          // Fallback registration
          localStorage.setItem("influvo_creator", JSON.stringify(profileData));
          router.push("/dashboard");
        }
      } catch (err) {
        console.error(err);
        localStorage.setItem("influvo_creator", JSON.stringify(profileData));
        router.push("/dashboard");
      } finally {
        setLoading(false);
      }
    } else {
      // Offline mode simulator
      setTimeout(() => {
        localStorage.setItem("influvo_creator", JSON.stringify(profileData));
        router.push("/dashboard");
        setLoading(false);
      }, 800);
    }
  };

  // Clear local storage to register a new profile
  const handleEditProfile = () => {
    // Populate form with existing data for quick editing
    if (creator) {
      setName(creator.name);
      setEmail(creator.email);
      setNiche(creator.niche);
      setPlatform(creator.platform);
      setAudience(creator.audience);
      setCountry(creator.country);
    }
    localStorage.removeItem("influvo_creator");
    setCreator(null);
  };

  // Pre-load a niche preset
  const handleSelectPreset = async (selectedNiche: string) => {
    setNiche(selectedNiche);
    
    // If we already have a profile, update it in localStorage + backend and redirect
    if (creator) {
      const updated = { ...creator, niche: selectedNiche };
      localStorage.setItem("influvo_creator", JSON.stringify(updated));
      setCreator(updated);
      if (backendActive) {
        try {
          await fetch(apiUrl("/api/register"), {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(updated)
          });
        } catch {}
      }
      router.push("/dashboard");
    }
  };

  return (
    <main className="min-h-screen grid-bg py-8 px-4 md:px-8 flex flex-col items-center justify-center relative overflow-hidden font-sans">
      
      {/* Decorative Pastel Background Blobs */}
      <div className="absolute top-[-100px] left-[-100px] w-[350px] h-[350px] rounded-full bg-pastel-pink/30 blur-3xl -z-10" />
      <div className="absolute bottom-[-150px] right-[-100px] w-[450px] h-[450px] rounded-full bg-neon-lime/20 blur-3xl -z-10" />
      
      <div className="max-w-xl w-full flex flex-col space-y-6">
        
        {/* Hackfluence Header */}
        <div className="inline-flex items-center space-x-2 bg-dark-charcoal text-white text-xs font-black px-4 py-2 rounded-full border-2 border-black neo-shadow w-fit">
          <Sparkles className="w-3.5 h-3.5 text-neon-lime" />
          <span>HACKFLUENCE 2026</span>
        </div>
        
        {/* INFLUVO Branding */}
        <div className="flex items-center space-x-4">
          <img src="/logo.png" alt="INFLUVO Logo" className="w-16 h-16 border-4 border-black shadow-[3px_3px_0px_0px_#000] rounded-xl object-contain bg-white shrink-0" />
          <div>
            <h1 className="text-5xl md:text-6xl font-black tracking-tight text-black relative inline-block">
              INFLUVO
              <span className="absolute bottom-1.5 left-0 w-full h-3 bg-neon-lime -z-10 border-t-2 border-black" />
            </h1>
            <p className="text-[10px] font-black text-gray-800 uppercase tracking-widest mt-1">
              YOUR PERSONAL AI CONTENT STRATEGIST
            </p>
            <p className="text-gray-500 font-bold italic mt-0.5 text-[10px]">
              "Discover Tomorrow's Trends Today."
            </p>
          </div>
        </div>

        {/* API & LLM Status Indicator */}
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center space-x-2 bg-white border-2 border-black rounded-lg px-3 py-1.5 w-fit neo-shadow">
            <span className={`w-2.5 h-2.5 rounded-full border border-black ${backendActive ? "bg-emerald-400" : "bg-orange-400"}`} />
            <span className="text-[10px] font-black text-black uppercase">
              {backendActive ? "API CONNECTED" : "OFFLINE DEMO"}
            </span>
          </div>
          <div className="flex items-center space-x-1.5 bg-pastel-yellow border-2 border-black rounded-lg px-3 py-1.5 w-fit neo-shadow">
            <Sparkles className="w-3 h-3 text-black" />
            <span className="text-[10px] font-black text-black uppercase">
              LLM: {llmModel.toUpperCase()}
            </span>
          </div>
        </div>

        {/* Quick Niche Presets Box */}
        <div className="bg-white border-4 border-black p-4 rounded-xl neo-shadow space-y-3">
          <h3 className="font-black text-xs uppercase flex items-center space-x-2 text-black">
            <Layers className="w-4 h-4 text-pastel-purple" />
            <span>Quick Niche Presets</span>
          </h3>
          <div className="flex flex-wrap gap-2">
            {["Technology", "AI", "Marketing", "Startups", "Finance", "Fitness", "Education", "Entertainment", "Lifestyle", "Politics", "Sports"].map((n) => (
              <button
                key={n}
                onClick={() => handleSelectPreset(n)}
                className={`px-3 py-1.5 rounded-lg border-2 border-black font-black text-[10px] uppercase transition-all duration-100 cursor-pointer ${
                  (creator ? creator.niche : niche) === n
                    ? "bg-neon-lime text-black translate-x-[1px] translate-y-[1px]"
                    : "bg-white text-black hover:bg-zinc-50"
                }`}
              >
                {n}
              </button>
            ))}
          </div>
        </div>

        {/* Dynamic Welcome Back / Registration Form Container */}
        {creator ? (
          /* WELCOME BACK SCREEN (Strictly matching Screenshot 1) */
          <div className="bg-white border-4 border-black p-6 rounded-xl neo-shadow-lg space-y-5 relative">
            <div className="flex items-center justify-between border-b-4 border-black pb-2">
              <h2 className="text-base md:text-lg font-black uppercase text-black tracking-tight">
                WELCOME BACK, {creator.name.toUpperCase()}!
              </h2>
              <button 
                onClick={handleEditProfile}
                className="text-[10px] font-black uppercase underline hover:text-red-500 cursor-pointer"
              >
                EDIT PROFILE
              </button>
            </div>
            
            {/* 4-Box Creator Details Grid */}
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-zinc-50 border-2 border-black p-2.5 rounded-lg">
                <span className="text-[9px] font-bold text-gray-500 uppercase block">Niche</span>
                <span className="text-xs font-black text-black uppercase">{creator.niche}</span>
              </div>
              <div className="bg-zinc-50 border-2 border-black p-2.5 rounded-lg">
                <span className="text-[9px] font-bold text-gray-500 uppercase block">Platform</span>
                <span className="text-xs font-black text-black uppercase">{creator.platform}</span>
              </div>
              <div className="bg-zinc-50 border-2 border-black p-2.5 rounded-lg">
                <span className="text-[9px] font-bold text-gray-500 uppercase block">Audience</span>
                <span className="text-xs font-black text-black uppercase">{creator.audience}</span>
              </div>
              <div className="bg-zinc-50 border-2 border-black p-2.5 rounded-lg">
                <span className="text-[9px] font-bold text-gray-500 uppercase block">Country</span>
                <span className="text-xs font-black text-black uppercase">{creator.country}</span>
              </div>
            </div>

            {/* Dual CTA Buttons (Yellow & Pink) */}
            <div className="grid grid-cols-2 gap-3 pt-2">
              <button
                onClick={() => router.push("/dashboard")}
                className="py-3 bg-pastel-yellow border-4 border-black font-black uppercase text-xs rounded-xl flex items-center justify-center space-x-2 neo-btn cursor-pointer"
              >
                <RefreshCw className="w-4 h-4 text-black" />
                <span>RUN DAILY SCAN</span>
              </button>

              <button
                onClick={() => router.push("/dashboard?preview=true")}
                className="py-3 bg-pastel-pink border-4 border-black font-black uppercase text-xs rounded-xl flex items-center justify-center space-x-2 neo-btn cursor-pointer"
              >
                <Mail className="w-4 h-4 text-black" />
                <span>EMAIL PREVIEW</span>
              </button>
            </div>
          </div>
        ) : (
          /* REGISTRATION FORM */
          <form onSubmit={handleRegister} className="bg-white border-4 border-black p-6 rounded-xl neo-shadow-lg space-y-4 relative">
            <div className="absolute top-4 right-4 bg-pastel-yellow border-2 border-black text-[9px] font-black px-2 py-0.5 rounded uppercase rotate-3">
              MVP FREE
            </div>
            
            <h2 className="text-md font-black uppercase flex items-center space-x-2 border-b-4 border-black pb-2 text-black">
              <UserPlus className="w-4 h-4 text-black" />
              <span>Register Creator Profile</span>
            </h2>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <label className="text-[9px] font-black uppercase text-gray-600">Name</label>
                <input
                  type="text"
                  placeholder="e.g. Siddharth"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full p-2 border-2 border-black rounded-lg font-bold text-xs bg-zinc-50 focus:bg-white focus:outline-none"
                  required
                />
              </div>
              <div className="space-y-1">
                <label className="text-[9px] font-black uppercase text-gray-600">Email</label>
                <input
                  type="email"
                  placeholder="e.g. target@briefs.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full p-2 border-2 border-black rounded-lg font-bold text-xs bg-zinc-50 focus:bg-white focus:outline-none"
                  required
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <label className="text-[9px] font-black uppercase text-gray-600">Niche</label>
                <select
                  value={niche}
                  onChange={(e) => setNiche(e.target.value)}
                  className="w-full p-2 border-2 border-black rounded-lg font-bold text-xs bg-zinc-50 focus:outline-none cursor-pointer"
                >
                  <option value="Technology">Technology</option>
                  <option value="AI">AI</option>
                  <option value="Marketing">Marketing</option>
                  <option value="Startups">Startups</option>
                  <option value="Finance">Finance</option>
                  <option value="Fitness">Fitness</option>
                  <option value="Education">Education</option>
                  <option value="Entertainment">Entertainment</option>
                  <option value="Lifestyle">Lifestyle</option>
                  <option value="Politics">Politics</option>
                  <option value="Sports">Sports</option>
                </select>
              </div>
              <div className="space-y-1">
                <label className="text-[9px] font-black uppercase text-gray-600">Main Platform</label>
                <select
                  value={platform}
                  onChange={(e) => setPlatform(e.target.value)}
                  className="w-full p-2 border-2 border-black rounded-lg font-bold text-xs bg-zinc-50 focus:outline-none cursor-pointer"
                >
                  <option value="LinkedIn">LinkedIn</option>
                  <option value="YouTube">YouTube</option>
                  <option value="Instagram">Instagram</option>
                  <option value="Twitter">X / Twitter</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <label className="text-[9px] font-black uppercase text-gray-600">Target Audience</label>
                <select
                  value={audience}
                  onChange={(e) => setAudience(e.target.value)}
                  className="w-full p-2 border-2 border-black rounded-lg font-bold text-xs bg-zinc-50 focus:outline-none cursor-pointer"
                >
                  <option value="Students">Students</option>
                  <option value="Professionals">Professionals</option>
                  <option value="Founders">Founders</option>
                  <option value="Marketers">Marketers</option>
                  <option value="Designers">Designers</option>
                  <option value="Parents">Parents</option>
                  <option value="Fitness Enthusiasts">Fitness Enthusiasts</option>
                  <option value="Investors">Investors</option>
                  <option value="General">General</option>
                </select>
              </div>
              <div className="space-y-1">
                <label className="text-[9px] font-black uppercase text-gray-600">Country</label>
                <input
                  type="text"
                  value={country}
                  onChange={(e) => setCountry(e.target.value)}
                  placeholder="e.g. India"
                  className="w-full p-2 border-2 border-black rounded-lg font-bold text-xs bg-zinc-50 focus:outline-none"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 bg-neon-lime text-black border-4 border-black font-black uppercase text-xs rounded-xl flex items-center justify-center space-x-2 neo-btn cursor-pointer"
            >
              <span>BUILD MY PERSONAL DASHBOARD</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>
        )}

        {/* Pricing Model Card (Strictly matching Screenshot 1) */}
        <div className="bg-white border-4 border-black p-4 rounded-xl neo-shadow flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="bg-pastel-pink border-2 border-black p-2 rounded-lg">
              <DollarSign className="w-5 h-5 text-black" />
            </div>
            <div>
              <span className="text-[9px] font-black uppercase text-gray-500">Tier: MVP Free</span>
              <p className="text-xs font-black text-black">3 DAILY BRIEF SUGGESTIONS</p>
            </div>
          </div>
          <button 
            onClick={() => alert("Creator Pro subscriptions are coming soon!")}
            className="px-3 py-2 bg-pastel-purple text-[10px] font-black uppercase border-2 border-black rounded-lg neo-btn cursor-pointer"
          >
            Upgrade
          </button>
        </div>

      </div>

    </main>
  );
}
