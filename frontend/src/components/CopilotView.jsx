import React, { useState, useRef, useEffect } from 'react';
import { Bot, Send, Sparkles, User, Zap } from 'lucide-react';
import { sendCopilotMessage } from '../api.js';

const QUICK_PROMPTS = [
  'Simulate the L1 supplier pushing back on press tonnage & scrap rate — give me exact rebuttals.',
  'Calculate our 5-year ₹ Crore impact if we shift manufacturing from Chakan/Pune to Zaheerabad or Chennai MRV.',
  'Draft a concise 5-bullet CFO Sourcing Committee brief recommending the award price and VAVE roadmap.',
  'Which tightest GD&T tolerance on this drawing is costing us the most CNC/process time, and how can R&D relax it safely?',
];

export default function CopilotView({ contextSnapshot, partName }) {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: `Hello! I am **Aven-M**, Mahindra's Sovereign ZBC & Strategic Sourcing Copilot powered by **Gemini 4 Hydrogen**.\n\nI have full live visibility into **${partName || 'your active RFQ'}**, including the deterministic ZBC should-cost sheet, operation cycle times, Tier-1 supplier quote variances, and Mahindra Company DNA.\n\nAsk me to role-play a supplier negotiation, run a localization scenario, or draft an executive sourcing memo.`,
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSend = async (textOverride) => {
    const query = (textOverride ?? input).trim();
    if (!query || loading) return;
    setInput('');
    const nextHistory = [...messages, { role: 'user', content: query }];
    setMessages(nextHistory);
    setLoading(true);
    try {
      const res = await sendCopilotMessage(query, contextSnapshot, nextHistory);
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: res.reply,
          tokens: res.tokens,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Error calling Gemini 4 Hydrogen: ${err.message}` },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden flex flex-col h-[calc(100vh-170px)] min-h-[540px]">
      <div className="px-5 py-3.5 border-b border-slate-800 bg-[#111A2E] flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[#E31837] to-rose-700 flex items-center justify-center shadow-lg shadow-[#E31837]/25">
            <Bot className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-bold text-white">Aven-M Negotiation &amp; Costing Copilot</h2>
              <span className="font-mono text-[10px] px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                LIVE • gemini-4-hydrogen
              </span>
            </div>
            <p className="text-[11px] text-slate-400">
              Grounded in active RFQ: <span className="text-sky-300 font-medium">{partName}</span>
            </p>
          </div>
        </div>
      </div>

      <div className="px-5 py-2.5 border-b border-slate-800/70 bg-slate-900/40 flex gap-2 overflow-x-auto">
        {QUICK_PROMPTS.map((q, idx) => (
          <button
            key={idx}
            onClick={() => handleSend(q)}
            disabled={loading}
            className="shrink-0 inline-flex items-center gap-1.5 text-[11px] px-3 py-1.5 rounded-xl bg-slate-800/80 hover:bg-slate-700/90 border border-slate-700/80 text-slate-200 transition cursor-pointer"
          >
            <Zap className="w-3 h-3 text-amber-400" />
            <span className="max-w-[260px] truncate">{q}</span>
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-y-auto p-5 space-y-4">
        {messages.map((m, idx) => (
          <div key={idx} className={`flex gap-3 ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {m.role !== 'user' && (
              <div className="w-7 h-7 rounded-lg bg-[#E31837]/20 border border-[#E31837]/40 flex items-center justify-center shrink-0 mt-0.5">
                <Sparkles className="w-3.5 h-3.5 text-[#FF4D6D]" />
              </div>
            )}
            <div
              className={`max-w-3xl rounded-2xl px-4 py-3 text-xs leading-relaxed whitespace-pre-wrap ${
                m.role === 'user'
                  ? 'bg-[#E31837] text-white'
                  : 'bg-slate-900/90 border border-slate-800 text-slate-200'
              }`}
            >
              {m.content}
              {m.tokens && (
                <div className="mt-2 pt-1.5 border-t border-slate-800/80 font-mono text-[10px] text-slate-500">
                  gemini-4-hydrogen • {m.tokens.toLocaleString()} tokens
                </div>
              )}
            </div>
            {m.role === 'user' && (
              <div className="w-7 h-7 rounded-lg bg-slate-800 border border-slate-700 flex items-center justify-center shrink-0 mt-0.5">
                <User className="w-3.5 h-3.5 text-slate-300" />
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="flex gap-3 items-center text-xs text-sky-300 font-mono">
            <div className="w-7 h-7 rounded-lg bg-sky-500/15 border border-sky-500/30 flex items-center justify-center animate-pulse">
              <Sparkles className="w-3.5 h-3.5 text-sky-400" />
            </div>
            Aven-M is reasoning with Gemini 4 Hydrogen...
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        className="p-4 border-t border-slate-800 bg-[#111A2E] flex gap-2.5"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask Aven-M to challenge a vendor quote, run a localization What-If, or draft a negotiation counter-offer..."
          className="flex-1 bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-sky-400"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-[#E31837] hover:bg-[#c81530] disabled:opacity-50 text-xs font-semibold text-white transition cursor-pointer"
        >
          <Send className="w-3.5 h-3.5" /> Send
        </button>
      </form>
    </div>
  );
}
