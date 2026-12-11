import React from 'react';
import {
  ArrowRight,
  BarChart3,
  CheckCircle2,
  Cpu,
  Lock,
  Shield,
  TrendingDown,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { formatInrShort } from '../api.js';

export default function PortfolioView({ parts, onSelectPart }) {
  const totalSavingsCr = parts.reduce((acc, p) => acc + (p.preview_savings_cr || 0), 0);
  const totalAnnualUnits = parts.reduce((acc, p) => acc + (p.annual_volume || 0), 0);
  const totalQuotedSpendCr = parts.reduce(
    (acc, p) => acc + ((p.preview_l1_inr || 0) * (p.annual_volume || 0)) / 1e7,
    0
  );
  const totalZbcSpendCr = parts.reduce(
    (acc, p) => acc + ((p.preview_should_cost_inr || 0) * (p.annual_volume || 0)) / 1e7,
    0
  );

  const chartData = parts.map((p) => ({
    name: p.part_name.split(' ').slice(0, 2).join(' '),
    'Savings (₹ Cr/yr)': p.preview_savings_cr,
  }));

  const advantages = [
    {
      issue: '1. Commodity Ceiling (Mechanical-Only)',
      solution: 'Extends beyond castings/forgings/sheet-metal/harnesses into INGLO 800V EV Power Electronics (Cu Busbars + PPS Overmold).',
    },
    {
      issue: '2. CAD / Engineering IP & Data Residency',
      solution: 'Runs 100% locally on Mahindra infrastructure; drawings & Company DNA never leave localhost storage.',
    },
    {
      issue: '3. LLM Math Hallucination / Audit Risk',
      solution: 'Hybrid architecture: Gemini 4 Hydrogen handles multimodal vision + routing; deterministic Python ZBC calculates every Rupee.',
    },
    {
      issue: '4. Cost-Engineer Adoption Friction',
      solution: 'Inline editable machine tonnage, cycle time, cavities, OEE, and scrap sliders recalculate ZBC in <30ms.',
    },
    {
      issue: '5. Vendor Lock-In of "Company DNA"',
      solution: 'Open JSON Company DNA Vault with instant export/import for Chakan, Nashik, Chennai MRV, and Zaheerabad clusters.',
    },
  ];

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
          <div className="text-[11px] font-mono uppercase text-slate-400">Active Pilot Portfolio</div>
          <div className="font-mono text-2xl font-bold text-white mt-1">{parts.length} RFQs</div>
          <div className="text-xs text-sky-400 mt-1">{totalAnnualUnits.toLocaleString('en-IN')} total annual units</div>
        </div>
        <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
          <div className="text-[11px] font-mono uppercase text-slate-400">L1 Quoted Annual Spend</div>
          <div className="font-mono text-2xl font-bold text-white mt-1">₹{totalQuotedSpendCr.toFixed(1)} Cr</div>
          <div className="text-xs text-slate-400 mt-1">vs. ₹{totalZbcSpendCr.toFixed(1)} Cr Mahindra ZBC</div>
        </div>
        <div className="bg-gradient-to-br from-emerald-950/60 to-[#0E1525] border border-emerald-500/35 rounded-2xl p-4">
          <div className="text-[11px] font-mono uppercase text-emerald-300 flex items-center gap-1.5">
            <TrendingDown className="w-3.5 h-3.5" /> Identified Annual Savings
          </div>
          <div className="font-mono text-2xl font-bold text-emerald-300 mt-1">
            ₹{totalSavingsCr.toFixed(2)} Cr/yr
          </div>
          <div className="text-xs text-emerald-200/80 mt-1">
            ₹{(totalSavingsCr * 5).toFixed(1)} Cr over 5-yr vehicle lifecycle
          </div>
        </div>
        <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
          <div className="text-[11px] font-mono uppercase text-slate-400 flex items-center gap-1.5">
            <Lock className="w-3.5 h-3.5 text-[#E31837]" /> Sovereign AI Architecture
          </div>
          <div className="font-mono text-lg font-bold text-white mt-1">Gemini 4 Hydrogen</div>
          <div className="text-xs text-slate-400 mt-1">Local Python ZBC • Zero SaaS Lock-in</div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        <div className="xl:col-span-5 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2 mb-3">
            <BarChart3 className="w-4 h-4 text-emerald-400" />
            Annual Savings Opportunity by Part (₹ Crores / Year)
          </h3>
          <div className="h-[260px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} layout="vertical" margin={{ top: 5, right: 20, left: 10, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" horizontal={false} />
                <XAxis type="number" tick={{ fill: '#94A3B8', fontSize: 11 }} tickFormatter={(v) => `₹${v}Cr`} />
                <YAxis type="category" dataKey="name" tick={{ fill: '#CBD5E1', fontSize: 11 }} width={115} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '10px', fontSize: '12px' }}
                  formatter={(v) => `₹${v} Cr/yr`}
                />
                <Bar dataKey="Savings (₹ Cr/yr)" fill="#10B981" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="xl:col-span-7 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
              <Shield className="w-4 h-4 text-[#E31837]" />
              How Mahindra PRAMAN-AI Solves LevelPlane&apos;s Enterprise Exit Triggers
            </h3>
            <span className="font-mono text-[10px] text-sky-400">IN-HOUSE SOVEREIGN REPLACEMENT</span>
          </div>
          <div className="space-y-2">
            {advantages.map((a, idx) => (
              <div key={idx} className="p-2.5 rounded-xl bg-slate-900/75 border border-slate-800 flex items-start gap-2.5">
                <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <div>
                  <div className="text-xs font-semibold text-white">{a.issue}</div>
                  <div className="text-[11px] text-slate-400 mt-0.5">{a.solution}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex items-center gap-2">
          <Cpu className="w-4 h-4 text-sky-400" />
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
            Mahindra Auto, Farm &amp; Born Electric RFQ Pipeline
          </span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-[10px] font-mono uppercase text-slate-400 bg-slate-900/50">
                <th className="py-2.5 px-4">Part / Vehicle Program</th>
                <th className="py-2.5 px-4">Commodity</th>
                <th className="py-2.5 px-4 text-right">Annual Vol</th>
                <th className="py-2.5 px-4 text-right">ZBC Should-Cost</th>
                <th className="py-2.5 px-4 text-right">L1 Quote</th>
                <th className="py-2.5 px-4 text-right">Savings Potential</th>
                <th className="py-2.5 px-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {parts.map((p) => (
                <tr key={p.id} className="hover:bg-slate-800/30">
                  <td className="py-3 px-4">
                    <div className="font-semibold text-white">{p.part_name}</div>
                    <div className="text-[11px] text-slate-400 font-mono">{p.part_number} • {p.vehicle_program}</div>
                  </td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 rounded-lg bg-slate-800 text-sky-300 text-[11px]">
                      {p.commodity}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-right font-mono text-slate-300">
                    {p.annual_volume.toLocaleString('en-IN')}
                  </td>
                  <td className="py-3 px-4 text-right font-mono font-semibold text-emerald-400">
                    {formatInrShort(p.preview_should_cost_inr)}
                  </td>
                  <td className="py-3 px-4 text-right font-mono text-slate-200">
                    {formatInrShort(p.preview_l1_inr)}
                  </td>
                  <td className="py-3 px-4 text-right font-mono font-bold text-emerald-300">
                    ₹{p.preview_savings_cr} Cr/yr
                  </td>
                  <td className="py-3 px-4 text-right">
                    <button
                      onClick={() => onSelectPart(p.id)}
                      className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-[#E31837] hover:bg-[#c81530] text-white text-[11px] font-semibold transition cursor-pointer"
                    >
                      Inspect <ArrowRight className="w-3 h-3" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
