"use client";

import React, { useState, useEffect, useRef } from 'react';
import { Send, CheckSquare, Square, Plus, Sparkles, ClipboardList } from 'lucide-react';
import { apiUrl, getChatWebSocketUrl } from '@/lib/api';

interface Message {
  role: 'user' | 'assistant';
  text: string;
}

interface Todo {
  id: number;
  text: string;
  completed: boolean;
}

interface InfluvoPanelProps {
  currentTrend?: string;
  creator?: any;
  activeModel?: string;
}

export default function InfluvoPanel({ currentTrend = "Apple Intelligence Integration", creator, activeModel = "gemini-3.1-flash-lite" }: InfluvoPanelProps) {
  // Chatbot State management
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', text: `Hey ${creator?.name || "Creator"}! Let's build something crazy out of today's trends. What are we brainstorming?` }
  ]);
  const [input, setInput] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  
  // Strategy Tasks To-Do State management
  const [todos, setTodos] = useState<Todo[]>([
    { id: 1, text: "Draft 30s short script on WebGPU Web Browsers", completed: false },
    { id: 2, text: "Schedule LinkedIn carousel mockups for Vibe Coding trend", completed: true }
  ]);
  const [todoInput, setTodoInput] = useState('');

  const chatEndRef = useRef<HTMLDivElement>(null);
  useEffect(() => { 
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' }); 
  }, [messages]);

  // Connects directly to the Gemini 3.5 Flash Streaming Chatbot (via WebSocket or SSE)
  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isStreaming) return;

    const userMessage = input;
    setInput('');
    setMessages(prev => [...prev, { role: 'user', text: userMessage }]);
    setMessages(prev => [...prev, { role: 'assistant', text: '' }]);
    setIsStreaming(true);

    let wsResolved = false;

    // Try WebSocket when running locally; use SSE directly on Vercel/production
    const wsUrl = getChatWebSocketUrl();
    if (!wsUrl) {
      runSSEFallback(userMessage);
      return;
    }

    try {
      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        ws.send(JSON.stringify({ 
          message: userMessage, 
          currentTrendContext: currentTrend,
          niche: creator?.niche || "Technology",
          platform: creator?.platform || "LinkedIn",
          audience: creator?.audience || "Students",
          country: creator?.country || "India"
        }));
      };

      ws.onmessage = (event) => {
        try {
          const parsed = JSON.parse(event.data);
          if (parsed.text === '[DONE]') {
            wsResolved = true;
            ws.close();
            setIsStreaming(false);
          } else if (parsed.text) {
            setMessages(prev => prev.map((m, idx) =>
              idx === prev.length - 1 ? { ...m, text: m.text + parsed.text } : m
            ));
          }
        } catch (err) {
          console.error("WS message parse error:", err);
        }
      };

      ws.onerror = (err) => {
        console.error("WS error, falling back to SSE stream:", err);
        ws.close();
        if (!wsResolved) {
          wsResolved = true;
          runSSEFallback(userMessage);
        }
      };
      
      ws.onclose = () => {
        setTimeout(() => {
          if (!wsResolved) {
            wsResolved = true;
            runSSEFallback(userMessage);
          }
        }, 100);
      };

    } catch (wsError) {
      console.warn("WebSocket initialization failed, falling back to SSE:", wsError);
      runSSEFallback(userMessage);
    }
  };

  const runSSEFallback = async (userMessage: string) => {
    try {
      const response = await fetch(apiUrl('/api/chat/stream'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          message: userMessage, 
          currentTrendContext: currentTrend,
          niche: creator?.niche || "Technology",
          platform: creator?.platform || "LinkedIn",
          audience: creator?.audience || "Students",
          country: creator?.country || "India"
        })
      });

      if (!response.ok) {
        throw new Error("HTTP error on stream connection");
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error("Failed to get response reader");
      }

      const decoder = new TextDecoder();
      let done = false;

      while (!done) {
        const { value, done: doneReading } = await reader.read();
        done = doneReading;
        const chunk = decoder.decode(value, { stream: !done });
        
        const lines = chunk.split('\n');
        lines.forEach(line => {
          if (line.startsWith('data: ')) {
            const dataStr = line.replace('data: ', '').trim();
            if (dataStr === '[DONE]') return;
            try {
              const parsed = JSON.parse(dataStr);
              if (parsed.text) {
                setMessages(prev => prev.map((m, idx) =>
                  idx === prev.length - 1 ? { ...m, text: m.text + parsed.text } : m
                ));
              }
            } catch (err) { /* Catch mid-buffer JSON parsing edge pieces */ }
          }
        });
      }
      setIsStreaming(false);
    } catch (error) {
      console.error("SSE reading failure, using simulated fallback:", error);
      // If server or connection fails, stream a mock response locally so the panel remains operational
      let index = 0;
      const mockWords = `### Strategy Breakdown for: ${currentTrend}\n\n1. **Hook**: "Everyone is talking about ${currentTrend}, but they are completely missing the real leverage point."\n2. **Distribution**: Run 5-step carousels on LinkedIn showing workflow comparison statistics.\n3. **Action Item**: Add prototype testing to the project's checklist.`.split(" ");
      
      const interval = setInterval(() => {
        if (index < mockWords.length) {
          const chunk = mockWords[index] + " ";
          setMessages(prev => prev.map((m, idx) =>
            idx === prev.length - 1 ? { ...m, text: m.text + chunk } : m
          ));
          index++;
        } else {
          clearInterval(interval);
          setIsStreaming(false);
        }
      }, 80);
    }
  };

  // To-Do Logic
  const addTodo = (e: React.FormEvent) => {
    e.preventDefault();
    if (!todoInput.trim()) return;
    setTodos([...todos, { id: Date.now(), text: todoInput, completed: false }]);
    setTodoInput('');
  };

  const toggleTodo = (id: number) => {
    setTodos(todos.map(t => t.id === id ? { ...t, completed: !t.completed } : t));
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6 p-1 bg-transparent">
      
      {/* NEO-BRUTALIST CHATBOT WINDOW */}
      <div className="bg-white border-4 border-black shadow-[6px_6px_0px_0px_#000] flex flex-col h-[480px] rounded-xl overflow-hidden">
        <div className="bg-[#A3E635] p-3.5 border-b-4 border-black flex justify-between items-center">
          <span className="font-black text-xs tracking-wider uppercase text-black flex items-center space-x-2">
            <Sparkles className="w-4 h-4 text-black" />
            <span>⚡ INFLUVO FLASH AGENT</span>
          </span>
          <span className="bg-white border-2 border-black text-[9px] font-black px-2 py-0.5 rounded uppercase">
            {activeModel.replace("gemini-", "").toUpperCase()}
          </span>
        </div>
        
        <div className="p-4 flex-1 overflow-y-auto space-y-4 font-bold text-xs text-black bg-zinc-50/50">
          {messages.map((msg, i) => (
            <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[85%] p-3.5 border-2 border-black rounded-lg shadow-[3px_3px_0px_0px_#000] overflow-hidden ${
                msg.role === 'user' ? 'bg-[#D9F2FF]' : 'bg-white'
              }`}>
                <p className="whitespace-pre-line break-words [overflow-wrap:anywhere] leading-relaxed text-black">{msg.text || "▍"}</p>
                {msg.role === 'assistant' && msg.text && (
                  <button 
                    onClick={() => setTodos([...todos, { id: Date.now(), text: `Task from AI: ${msg.text.replace(/###/g, "").replace(/\*\*/g, "").slice(0, 45)}...`, completed: false }])}
                    className="mt-3 text-[9px] bg-[#FFF066] border-2 border-black font-black px-2 py-1 hover:translate-y-[-1px] active:translate-y-[0px] block transition-all uppercase rounded cursor-pointer"
                  >
                    + Export to Task List
                  </button>
                )}
              </div>
            </div>
          ))}
          <div ref={chatEndRef} />
        </div>

        <form onSubmit={handleSendMessage} className="border-t-4 border-black p-3 bg-zinc-100 flex gap-2">
          <input 
            type="text" 
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={`Ask anything about "${currentTrend}"...`}
            className="flex-1 p-2.5 border-2 border-black font-black outline-none text-xs focus:bg-white rounded-lg"
          />
          <button type="submit" className="bg-[#A3E635] border-2 border-black font-black text-xs px-5 shadow-[3px_3px_0px_0px_#000] active:translate-x-[2px] active:translate-y-[2px] active:shadow-none transition-all cursor-pointer rounded-lg uppercase">
            ASK
          </button>
        </form>
      </div>

      {/* STRATEGY TASKS MANAGEMENT */}
      <div className="bg-white border-4 border-black shadow-[6px_6px_0px_0px_#000] flex flex-col h-[480px] rounded-xl overflow-hidden">
        <div className="bg-[#FFF066] p-3.5 border-b-4 border-black flex items-center justify-between">
          <span className="font-black text-xs tracking-wider uppercase text-black flex items-center space-x-2">
            <ClipboardList className="w-4 h-4 text-black" />
            <span>📋 CONTENT STRATEGY TASKS</span>
          </span>
          <span className="bg-white border-2 border-black text-[9px] font-black px-2 py-0.5 rounded uppercase">
            {todos.filter(t => t.completed).length}/{todos.length} Done
          </span>
        </div>

        <div className="p-4 flex-1 overflow-y-auto space-y-3 bg-zinc-50/50">
          {todos.map(todo => (
            <div 
              key={todo.id} 
              onClick={() => toggleTodo(todo.id)}
              className="flex items-center gap-3 p-3 border-2 border-black bg-white shadow-[3px_3px_0px_0px_#000] cursor-pointer hover:bg-zinc-50 transition-colors rounded-lg"
            >
              <div className="shrink-0 text-black">
                {todo.completed ? (
                  <CheckSquare className="w-5 h-5 fill-[#A3E635] text-black" />
                ) : (
                  <Square className="w-5 h-5 text-black" />
                )}
              </div>
              <span className={`text-xs font-black leading-tight ${todo.completed ? 'line-through text-gray-400' : 'text-black'}`}>
                {todo.text}
              </span>
            </div>
          ))}
        </div>

        <form onSubmit={addTodo} className="border-t-4 border-black p-3 bg-zinc-100 flex gap-2">
          <input 
            type="text" 
            value={todoInput}
            onChange={(e) => setTodoInput(e.target.value)}
            placeholder="Add structured workflow item..."
            className="flex-1 p-2.5 border-2 border-black font-black outline-none text-xs focus:bg-white rounded-lg"
          />
          <button type="submit" className="bg-white border-2 border-black font-black text-xs px-5 shadow-[3px_3px_0px_0px_#000] active:translate-x-[2px] active:translate-y-[2px] active:shadow-none transition-all cursor-pointer rounded-lg uppercase">
            ADD
          </button>
        </form>
      </div>

    </div>
  );
}
