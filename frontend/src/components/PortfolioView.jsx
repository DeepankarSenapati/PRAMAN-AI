import React from 'react';
import {
  ArrowRight,
  BarChart3,
  CheckCircle2,
  Cpu,
  Globe,
  Lock,
  Shield,
  TrendingDown,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { formatUnitValue } from '../api.js';

export default function PortfolioView({
  pack,
  samples,
  crossPortfolio,
  onSelectSample,
  onSwitchPack,
}) {
  const activeSavingsCr = samples.reduce((acc, s) => acc + (s.preview_savings_cr || 0), 0);
  const activeSpendCr = samples.reduce((acc, s) => acc + (s.preview_total_cr || 0), 0);

  const packChartData = (crossPortfolio?.by_pack || []).map((p) => ({
    id: p.pack_id,
    name: p.pack_code,
    entity: p.mahindra_entity,
    savings: p.savings_cr,
    color: p.accent_color || '#10B981',
  }));

  const sampleChartData = samples.map((s) => ({
    name: s.title.split(' ').slice(0, 3).join(' '),
    'Savings (₹ Cr)': s.preview_savings_cr,
  }));

  return (
    <div className="space-y-4">
      {/* Cross-Vertical Group Executive KPI Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-gradient-to-br from-emerald-950/60 to-[#0E1525] border border-emerald-500/40 rounded-2xl p-4">
          <div className="text-[11px] font-mono uppercase text-emerald-300 flex items-center gap-1.5">
            <Globe className="w-3.5 h-3.5" /> PRAMAN-AI Platform Savings
          </div>
          <div className="font-mono text-2xl font-extrabold text-emerald-300 mt-1">
            ₹{(crossPortfolio?.grand_identified_savings_cr || activeSavingsCr).toFixed(2)} Cr
          </div>
          <div className="text-xs text-emerald-200/80 mt-1">
            Across {crossPortfolio?.total_packs || 5} Plugins • {crossPortfolio?.total_packages || samples.length} Pilot Audits
          </div>
        </div>

        <div className="bg-[#0E1525] border border-sky-500/30 rounded-2xl p-4">
          <div className="text-[11px] font-mono uppercase text-sky-400">
            Active Plugin: {pack?.code}
          </div>
          <div className="font-mono text-2xl font-bold text-white mt-1">
            ₹{activeSavingsCr.toFixed(2)} Cr
          </div>
          <div className="text-xs text-slate-400 mt-1">
            {samples.length} packages • {pack?.mahindra_entity}
          </div>
        </div>

        <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
          <div className="text-[11px] font-mono uppercase text-slate-400">Active Plugin ZBC Scope</div>
          <div className="font-mono text-2xl font-bold text-white mt-1">
            ₹{activeSpendCr.toFixed(1)} Cr
          </div>
          <div className="text-xs text-slate-400 mt-1">
            B2B Target: {pack?.external_b2b_market?.slice(0, 42)}
          </div>
        </div>

        <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
          <div className="text-[11px] font-mono uppercase text-slate-400 flex items-center gap-1.5">
            <Lock className="w-3.5 h-3.5 text-[#E31837]" /> Sovereign Architecture
          </div>
          <div className="font-mono text-lg font-bold text-white mt-1">85% Core / 15% Pack</div>
          <div className="text-xs text-slate-400 mt-1">Gemini 4 Hydrogen + Deterministic Python</div>
        </div>
      </div>

      {/* Cross-Vertical Rollup Chart + Active Pack Strategic Advantages */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        <div className="xl:col-span-6 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-emerald-400" />
              Multi-Vertical Savings Across All 5 PRAMAN Plugins (₹ Cr)
            </h3>
            <span className="font-mono text-[10px] text-sky-400">CLICK BAR TO SWITCH PLUGIN</span>
          </div>
          <div className="h-[250px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={packChartData} margin={{ top: 8, right: 16, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" vertical={false} />
                <XAxis dataKey="name" tick={{ fill: '#CBD5E1', fontSize: 10 }} />
                <YAxis tick={{ fill: '#94A3B8', fontSize: 11 }} tickFormatter={(v) => `₹${v}Cr`} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '10px', fontSize: '12px' }}
                  formatter={(v) => [`₹${v} Cr`, 'Identified Savings']}
                />
                <Bar
                  dataKey="savings"
                  radius={[6, 6, 0, 0]}
                  cursor="pointer"
                  onClick={(entry) => entry?.id && onSwitchPack && onSwitchPack(entry.id)}
                >
                  {packChartData.map((entry) => (
                    <Cell key={entry.id} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-5 gap-1.5 mt-2">
            {(crossPortfolio?.by_pack || []).map((p) => (
              <button
                key={p.pack_id}
                onClick={() => onSwitchPack && onSwitchPack(p.pack_id)}
                className={`p-2 rounded-xl border text-left transition cursor-pointer ${
                  pack?.id === p.pack_id
                    ? 'bg-slate-800 border-sky-400/60'
                    : 'bg-slate-900/70 border-slate-800 hover:border-slate-700'
                }`}
              >
                <div className="font-mono text-[10px] font-bold text-white truncate">{p.pack_code.replace('PRAMAN-', '')}</div>
                <div className="font-mono text-xs font-bold text-emerald-400">₹{p.savings_cr}Cr</div>
              </button>
            ))}
          </div>
        </div>

        <div className="xl:col-span-6 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
              <Shield className="w-4 h-4 text-[#E31837]" />
              {pack?.code} Sovereign Edge — {pack?.mahindra_entity}
            </h3>
            <span className="font-mono text-[10px] text-sky-400">{pack?.badge}</span>
          </div>
          <div className="space-y-2">
            {(pack?.strategic_advantages || []).map((a, idx) => (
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

      {/* Active Vertical Pipeline Table */}
      <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Cpu className="w-4 h-4 text-sky-400" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
              {pack?.code} Active Audit Pipeline ({pack?.mahindra_entity})
            </span>
          </div>
          <span className="font-mono text-[10px] text-emerald-400 flex items-center gap-1">
            <TrendingDown className="w-3.5 h-3.5" /> Total: ₹{activeSavingsCr.toFixed(2)} Cr
          </span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-[10px] font-mono uppercase text-slate-400 bg-slate-900/50">
                <th className="py-2.5 px-4">Package / Program</th>
                <th className="py-2.5 px-4">Category</th>
                <th className="py-2.5 px-4">Scale</th>
                <th className="py-2.5 px-4 text-right">Deterministic ZBC</th>
                <th className="py-2.5 px-4 text-right">L1 Quote</th>
                <th className="py-2.5 px-4 text-right">Identified Savings</th>
                <th className="py-2.5 px-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {samples.map((s) => (
                <tr key={s.id} className="hover:bg-slate-800/30">
                  <td className="py-3 px-4">
                    <div className="font-semibold text-white">{s.title}</div>
                    <div className="text-[11px] text-slate-400 font-mono">{s.doc_code} • {s.program}</div>
                  </td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 rounded-lg bg-slate-800 text-sky-300 text-[11px]">
                      {s.category}
                    </span>
                  </td>
                  <td className="py-3 px-4 font-mono text-slate-300">{s.scale_label}</td>
                  <td className="py-3 px-4 text-right font-mono font-semibold text-emerald-400">
                    {formatUnitValue(s.preview_should_cost, s.preview_unit_symbol, s.preview_unit_decimals)}
                  </td>
                  <td className="py-3 px-4 text-right font-mono text-slate-200">
                    {formatUnitValue(s.preview_l1, s.preview_unit_symbol, s.preview_unit_decimals)}
                  </td>
                  <td className="py-3 px-4 text-right font-mono font-bold text-emerald-300">
                    ₹{s.preview_savings_cr} Cr
                  </td>
                  <td className="py-3 px-4 text-right">
                    <button
                      onClick={() => onSelectSample(s.id)}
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
