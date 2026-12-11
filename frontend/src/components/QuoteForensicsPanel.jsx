import React, { useState } from 'react';
import {
  Award,
  Check,
  Copy,
  Lightbulb,
  Mail,
  Scale,
  TrendingDown,
  Zap,
} from 'lucide-react';
import { formatUnitValue } from '../api.js';

export default function QuoteForensicsPanel({ pack, quoteAnalysis, factPack }) {
  const [copied, setCopied] = useState(false);

  if (!quoteAnalysis || !pack) return null;

  const unitSym = quoteAnalysis.unit_symbol || pack.primary_unit_label || '₹';
  const unitDec = quoteAnalysis.unit_decimals ?? 2;
  const labels = pack.entity_labels || {};

  const copyEmail = () => {
    if (!factPack?.action_email_draft) return;
    navigator.clipboard.writeText(factPack.action_email_draft);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const getStatusBadge = (status, pct) => {
    if (status === 'HIGH_OVERQUOTE') {
      return (
        <span className="font-mono text-[11px] px-2 py-0.5 rounded-full bg-rose-500/15 text-rose-300 border border-rose-500/35 shrink-0">
          +{pct}% HIGH LEAKAGE
        </span>
      );
    }
    if (status === 'NEGOTIATE') {
      return (
        <span className="font-mono text-[11px] px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-300 border border-amber-500/35 shrink-0">
          +{pct}% NEGOTIATE
        </span>
      );
    }
    return (
      <span className="font-mono text-[11px] px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/35 shrink-0">
        {pct >= 0 ? `+${pct}%` : `${pct}%`} NEAR TARGET
      </span>
    );
  };

  return (
    <div className="space-y-4">
      {factPack && (
        <div className="bg-gradient-to-r from-[#171122] via-[#131B2E] to-[#0E1525] border border-[#E31837]/35 rounded-2xl p-4">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="space-y-1.5 max-w-3xl">
              <div className="inline-flex items-center gap-1.5 text-[11px] font-mono uppercase tracking-wider text-[#FF4D6D]">
                <Award className="w-3.5 h-3.5" />
                Aven-M Executive Verdict — {pack.code} (Gemini 4 Hydrogen)
              </div>
              <p className="text-sm text-slate-100 leading-relaxed font-medium">
                {factPack.executive_verdict}
              </p>
              <p className="text-xs text-slate-400">
                <strong className="text-slate-200">Recommended Strategy:</strong> {factPack.recommended_strategy}
              </p>
            </div>
            <div className="bg-slate-950/70 border border-emerald-500/30 rounded-xl px-4 py-3 text-right shrink-0">
              <div className="text-[10px] font-mono uppercase text-emerald-400">Target Settlement / Award</div>
              <div className="font-mono text-2xl font-bold text-white mt-0.5">
                {formatUnitValue(factPack.target_negotiated_unit_value, unitSym, unitDec)}
              </div>
              <div className="text-[11px] text-slate-400 font-mono">
                Band: {formatUnitValue(quoteAnalysis.target_band_low, unitSym, unitDec)} – {formatUnitValue(quoteAnalysis.target_band_high, unitSym, unitDec)}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Multi-Vendor / Claim Variance Cards */}
      <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800/80 bg-[#111A2E] flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Scale className="w-4 h-4 text-sky-400" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
              Normalized {labels.vendor_singular || 'Vendor'} Variance Forensics &amp; Padding Audit
            </span>
          </div>
          <span className="text-[11px] font-mono text-slate-400">
            Ranked L1 → L{quoteAnalysis.quotes.length} vs. {pack.code} ZBC ({formatUnitValue(quoteAnalysis.should_cost_unit_value, unitSym, unitDec)})
          </span>
        </div>

        <div
          className={`grid grid-cols-1 ${
            quoteAnalysis.quotes.length === 2 ? 'lg:grid-cols-2' : 'lg:grid-cols-3'
          } divide-y lg:divide-y-0 lg:divide-x divide-slate-800/80`}
        >
          {quoteAnalysis.quotes.map((q, idx) => {
            const challenge = factPack?.vendor_challenges?.find(
              (c) =>
                c.vendor_name.toLowerCase().includes(q.vendor_name.split(' ')[0].toLowerCase()) ||
                q.vendor_name.toLowerCase().includes(c.vendor_name.split(' ')[0].toLowerCase())
            );
            const bc = q.bucket_comparison;
            return (
              <div key={q.vendor_id || idx} className="p-4 flex flex-col justify-between space-y-3">
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded bg-slate-800 text-sky-300">
                          L{idx + 1}
                        </span>
                        <h4 className="text-sm font-semibold text-white leading-snug">{q.vendor_name}</h4>
                      </div>
                      <p className="text-[11px] text-slate-400 mt-0.5">
                        {q.location} • {q.lead_time_label}
                      </p>
                    </div>
                    {getStatusBadge(q.status, q.variance_pct)}
                  </div>

                  <div className="flex items-baseline justify-between bg-slate-900/80 border border-slate-800 rounded-xl p-3">
                    <div>
                      <div className="text-[10px] font-mono uppercase text-slate-400">Submitted Quote</div>
                      <div className="font-mono text-lg font-bold text-white">
                        {formatUnitValue(q.quoted_unit_value, unitSym, unitDec)}
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="text-[10px] font-mono uppercase text-slate-400">Delta vs. ZBC</div>
                      <div
                        className={`font-mono text-xs font-bold ${
                          q.variance_unit > 0 ? 'text-rose-400' : 'text-emerald-400'
                        }`}
                      >
                        {q.variance_unit > 0 ? '+' : ''}
                        {formatUnitValue(q.variance_unit, unitSym, unitDec)}
                      </div>
                      <div className="text-[11px] font-mono text-emerald-400">
                        Save ₹{q.annual_savings_cr} Cr{quoteAnalysis.lifecycle_years > 1 ? '/yr' : ''}
                      </div>
                    </div>
                  </div>

                  <div className="space-y-1.5 text-xs">
                    {['b1', 'b2', 'b3', 'b4'].map((bk) => {
                      const row = bc[bk];
                      return (
                        <div key={bk} className="flex items-center justify-between text-[11px]">
                          <span className="text-slate-400 truncate pr-2">{row.label}</span>
                          <div className="flex items-center gap-2 font-mono shrink-0">
                            <span className="text-slate-200">{Number(row.quoted).toLocaleString('en-IN', { maximumFractionDigits: unitDec })}</span>
                            <span
                              className={`w-18 text-right ${
                                row.variance > 0 ? 'text-rose-400 font-semibold' : 'text-emerald-400'
                              }`}
                            >
                              {row.variance >= 0 ? '+' : ''}
                              {Number(row.variance).toFixed(unitDec === 0 ? 0 : 2)}
                            </span>
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  <div className="p-2.5 rounded-xl bg-amber-500/8 border border-amber-500/20 text-[11px]">
                    <div className="font-mono text-[10px] uppercase text-amber-400 font-semibold">
                      Top Padding Driver: {q.top_variance_driver} ({q.top_variance_unit >= 0 ? '+' : ''}
                      {Number(q.top_variance_unit).toFixed(unitDec === 0 ? 0 : 2)})
                    </div>
                    <p className="text-slate-300 mt-1 leading-relaxed">
                      {challenge ? challenge.primary_padding_exposed : q.vendor_notes}
                    </p>
                  </div>

                  {challenge?.negotiation_talking_points && (
                    <div className="space-y-1.5 pt-1">
                      <div className="text-[10px] font-mono uppercase text-sky-400 font-semibold">
                        Fact-Based Audit Challenges
                      </div>
                      <ul className="space-y-1">
                        {challenge.negotiation_talking_points.map((pt, i) => (
                          <li key={i} className="text-[11px] text-slate-300 flex items-start gap-1.5">
                            <Zap className="w-3 h-3 text-[#E31837] shrink-0 mt-0.5" />
                            <span>{pt}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>

                {challenge && (
                  <div className="pt-2.5 border-t border-slate-800/80 flex items-center justify-between text-xs">
                    <span className="text-slate-400">Opening Counter-Offer:</span>
                    <span className="font-mono font-bold text-emerald-400">
                      {formatUnitValue(challenge.target_counter_offer, unitSym, unitDec)}
                    </span>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Value Engineering + Counter-Offer Email / Settlement Notice */}
      {factPack && (
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
          <div className="xl:col-span-6 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
                <Lightbulb className="w-4 h-4 text-amber-400" />
                {labels.ve_title || 'Value Engineering & Optimization Ideas'}
              </h3>
              <span className="text-[11px] font-mono text-emerald-400">Beyond Bid Negotiation</span>
            </div>

            <div className="space-y-2.5">
              {(factPack.value_engineering_ideas || []).map((idea, idx) => (
                <div
                  key={idx}
                  className="p-3 rounded-xl bg-slate-900/75 border border-slate-800 hover:border-emerald-500/35 transition"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="text-xs font-semibold text-white">{idea.title}</div>
                      <p className="text-[11px] text-slate-300 mt-0.5 leading-relaxed">
                        {idea.engineering_change}
                      </p>
                    </div>
                    <div className="text-right shrink-0">
                      <div className="inline-flex items-center gap-1 font-mono text-xs font-bold text-emerald-400 bg-emerald-500/10 border border-emerald-500/25 px-2 py-0.5 rounded-lg">
                        <TrendingDown className="w-3 h-3" /> -{formatUnitValue(idea.estimated_savings_unit, unitSym, unitDec)}
                      </div>
                      <div className="font-mono text-[10px] text-slate-400 mt-1">
                        ₹{Number(idea.estimated_total_savings_cr || 0).toFixed(2)} Cr • {idea.feasibility}
                      </div>
                    </div>
                  </div>
                  <p className="text-[11px] text-slate-400 mt-1.5 border-t border-slate-800/70 pt-1.5">
                    {idea.impact_note}
                  </p>
                </div>
              ))}
            </div>
          </div>

          <div className="xl:col-span-6 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4 flex flex-col">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
                <Mail className="w-4 h-4 text-[#E31837]" />
                {labels.email_title || 'Counter-Offer / Audit Notice Draft'}
              </h3>
              <button
                onClick={copyEmail}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 transition cursor-pointer"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                {copied ? 'Copied!' : 'Copy Draft'}
              </button>
            </div>
            <pre className="flex-1 whitespace-pre-wrap font-sans text-xs text-slate-200 leading-relaxed bg-slate-950/70 border border-slate-800 rounded-xl p-4 overflow-y-auto max-h-[360px]">
              {factPack.action_email_draft}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
