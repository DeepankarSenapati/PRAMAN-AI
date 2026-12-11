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
import { formatInr } from '../api.js';

export default function QuoteForensicsPanel({ quoteAnalysis, factPack, annualVolume }) {
  const [copied, setCopied] = useState(false);

  if (!quoteAnalysis) return null;

  const copyEmail = () => {
    if (!factPack?.negotiation_email_draft) return;
    navigator.clipboard.writeText(factPack.negotiation_email_draft);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const getStatusBadge = (status, pct) => {
    if (status === 'HIGH_OVERQUOTE') {
      return (
        <span className="font-mono text-[11px] px-2 py-0.5 rounded-full bg-rose-500/15 text-rose-300 border border-rose-500/35">
          +{pct}% HIGH OVERQUOTE
        </span>
      );
    }
    if (status === 'NEGOTIATE') {
      return (
        <span className="font-mono text-[11px] px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-300 border border-amber-500/35">
          +{pct}% NEGOTIATE
        </span>
      );
    }
    return (
      <span className="font-mono text-[11px] px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/35">
        {pct >= 0 ? `+${pct}%` : `${pct}%`} NEAR ZBC TARGET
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
                Aven-M Executive Sourcing Verdict (Gemini 4 Hydrogen)
              </div>
              <p className="text-sm text-slate-100 leading-relaxed font-medium">
                {factPack.executive_verdict}
              </p>
              <p className="text-xs text-slate-400">
                <strong className="text-slate-200">Recommended Award Strategy:</strong> {factPack.recommended_award_strategy}
              </p>
            </div>
            <div className="bg-slate-950/70 border border-emerald-500/30 rounded-xl px-4 py-3 text-right shrink-0">
              <div className="text-[10px] font-mono uppercase text-emerald-400">Target Award Price</div>
              <div className="font-mono text-2xl font-bold text-white mt-0.5">
                {formatInr(factPack.target_negotiated_price_inr)}
              </div>
              <div className="text-[11px] text-slate-400">
                ZBC Band: {formatInr(quoteAnalysis.target_band_low_inr)} – {formatInr(quoteAnalysis.target_band_high_inr)}
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800/80 bg-[#111A2E] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Scale className="w-4 h-4 text-sky-400" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
              Normalized Tier-1 Supplier Quote Forensics &amp; Padding Audit
            </span>
          </div>
          <span className="text-[11px] font-mono text-slate-400">
            Ranked L1 → L{quoteAnalysis.quotes.length} vs. Mahindra ZBC ({formatInr(quoteAnalysis.should_cost_inr)})
          </span>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 divide-y lg:divide-y-0 lg:divide-x divide-slate-800/80">
          {quoteAnalysis.quotes.map((q, idx) => {
            const challenge = factPack?.supplier_challenges?.find(
              (c) =>
                c.supplier_name.toLowerCase().includes(q.supplier_name.split(' ')[0].toLowerCase()) ||
                q.supplier_name.toLowerCase().includes(c.supplier_name.split(' ')[0].toLowerCase())
            );
            return (
              <div key={q.supplier_id || idx} className="p-4 flex flex-col justify-between space-y-3">
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded bg-slate-800 text-sky-300">
                          L{idx + 1}
                        </span>
                        <h4 className="text-sm font-semibold text-white">{q.supplier_name}</h4>
                      </div>
                      <p className="text-[11px] text-slate-400 mt-0.5">
                        {q.location} • Lead Time: {q.lead_time_weeks} wks
                      </p>
                    </div>
                    {getStatusBadge(q.status, q.variance_pct)}
                  </div>

                  <div className="flex items-baseline justify-between bg-slate-900/80 border border-slate-800 rounded-xl p-3">
                    <div>
                      <div className="text-[10px] font-mono uppercase text-slate-400">Quoted Price</div>
                      <div className="font-mono text-xl font-bold text-white">{formatInr(q.quoted_total_inr)}</div>
                    </div>
                    <div className="text-right">
                      <div className="text-[10px] font-mono uppercase text-slate-400">Delta vs. ZBC</div>
                      <div
                        className={`font-mono text-sm font-bold ${
                          q.variance_inr > 0 ? 'text-rose-400' : 'text-emerald-400'
                        }`}
                      >
                        {q.variance_inr > 0 ? '+' : ''}
                        {formatInr(q.variance_inr)}/pc
                      </div>
                      <div className="text-[11px] font-mono text-emerald-400">
                        Save ₹{q.annual_savings_cr} Cr/yr
                      </div>
                    </div>
                  </div>

                  <div className="space-y-1.5 text-xs">
                    {[
                      { label: 'Material & BOP', data: q.bucket_comparison.material_and_bop },
                      { label: 'Conversion & OH', data: q.bucket_comparison.conversion_and_oh },
                      { label: 'Tooling Amort', data: q.bucket_comparison.tooling_amort },
                      { label: 'Commercial & Margin', data: q.bucket_comparison.commercial_margin_pkg },
                    ].map((row) => (
                      <div key={row.label} className="flex items-center justify-between text-[11px]">
                        <span className="text-slate-400">{row.label}</span>
                        <div className="flex items-center gap-2 font-mono">
                          <span className="text-slate-200">{formatInr(row.data.quoted)}</span>
                          <span
                            className={`w-16 text-right ${
                              row.data.variance > 8
                                ? 'text-rose-400 font-semibold'
                                : row.data.variance > 0
                                ? 'text-amber-300'
                                : 'text-emerald-400'
                            }`}
                          >
                            {row.data.variance >= 0 ? '+' : ''}
                            {row.data.variance.toFixed(1)}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="p-2.5 rounded-xl bg-amber-500/8 border border-amber-500/20 text-[11px]">
                    <div className="font-mono text-[10px] uppercase text-amber-400 font-semibold">
                      Top Padding Driver: {q.top_variance_driver} (+₹{q.top_variance_inr.toFixed(1)}/pc)
                    </div>
                    <p className="text-slate-300 mt-1 leading-relaxed">
                      {challenge ? challenge.primary_padding_exposed : q.supplier_notes}
                    </p>
                  </div>

                  {challenge?.negotiation_talking_points && (
                    <div className="space-y-1.5 pt-1">
                      <div className="text-[10px] font-mono uppercase text-sky-400 font-semibold">
                        Fact-Based Negotiation Challenges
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
                      {formatInr(challenge.target_counter_offer_inr)}/pc
                    </span>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {factPack && (
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
          <div className="xl:col-span-6 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
                <Lightbulb className="w-4 h-4 text-amber-400" />
                VAVE (Value Analysis / Value Engineering) Design-to-Cost Ideas
              </h3>
              <span className="text-[11px] font-mono text-emerald-400">
                Extra Savings Beyond Negotiation
              </span>
            </div>

            <div className="space-y-2.5">
              {(factPack.vave_teardown_ideas || []).map((idea, idx) => {
                const annCr = ((idea.estimated_savings_per_part_inr * (annualVolume || 60000)) / 1e7).toFixed(2);
                return (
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
                          <TrendingDown className="w-3 h-3" /> -₹{idea.estimated_savings_per_part_inr}/pc
                        </div>
                        <div className="font-mono text-[10px] text-slate-400 mt-1">
                          ₹{annCr} Cr/yr • {idea.feasibility}
                        </div>
                      </div>
                    </div>
                    <p className="text-[11px] text-slate-400 mt-1.5 border-t border-slate-800/70 pt-1.5">
                      {idea.impact_note}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="xl:col-span-6 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4 flex flex-col">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
                <Mail className="w-4 h-4 text-[#E31837]" />
                Mahindra Strategic Sourcing — Counter-Offer Email Draft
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
              {factPack.negotiation_email_draft}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
