import React from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  Calculator,
  Cog,
  Package,
  RotateCcw,
  SlidersHorizontal,
} from 'lucide-react';
import { formatInr, formatInrShort } from '../api.js';

export default function CostWaterfallAndSimulator({
  shouldCost,
  quoteAnalysis,
  simParams,
  onSimChange,
  onOpChange,
  onResetSim,
  dna,
  clusterId,
  isRecalculating,
}) {
  if (!shouldCost) return null;

  const b = shouldCost.cost_buckets;
  const cluster = dna?.clusters?.[clusterId];
  const machineOptions = cluster ? Object.entries(cluster.machine_hour_rates) : [];

  const bucketData = [
    { name: 'Net Material', value: b.net_material_inr, color: '#38BDF8' },
    { name: 'Bought-Out', value: b.bought_out_parts_inr, color: '#818CF8' },
    { name: 'Conversion', value: b.conversion_inr, color: '#F59E0B' },
    { name: 'Overhead & Rej', value: +(b.overhead_inr + b.rejection_inr).toFixed(2), color: '#FB923C' },
    { name: 'Tooling Amort', value: b.tooling_amort_inr, color: '#A78BFA' },
    { name: 'Pkg, SG&A & Mgn', value: +(b.packaging_logistics_inr + b.sga_inr + b.supplier_margin_inr).toFixed(2), color: '#10B981' },
  ].filter((d) => d.value > 0);

  const compareData = [
    {
      name: 'Mahindra ZBC',
      Material: +(b.net_material_inr + b.bought_out_parts_inr).toFixed(2),
      Conversion: +(b.conversion_inr + b.rejection_inr + b.overhead_inr).toFixed(2),
      Tooling: b.tooling_amort_inr,
      Commercial: +(b.packaging_logistics_inr + b.sga_inr + b.supplier_margin_inr).toFixed(2),
    },
    ...(quoteAnalysis?.quotes || []).map((q) => ({
      name: q.supplier_name.split(' ')[0] + ' ' + (q.supplier_name.split(' ')[1] || ''),
      Material: q.bucket_comparison.material_and_bop.quoted,
      Conversion: q.bucket_comparison.conversion_and_oh.quoted,
      Tooling: q.bucket_comparison.tooling_amort.quoted,
      Commercial: q.bucket_comparison.commercial_margin_pkg.quoted,
    })),
  ];

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        <div className="xl:col-span-7 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4 flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
                <Calculator className="w-4 h-4 text-emerald-400" />
                Deterministic ZBC Should-Cost vs. Supplier Quotes (₹ / Part)
              </h3>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Every Rupee is mathematically computed by Mahindra&apos;s local Python ZBC engine — zero LLM math hallucination.
              </p>
            </div>
            {isRecalculating && (
              <span className="text-[10px] font-mono text-sky-400 animate-pulse">RECALCULATING...</span>
            )}
          </div>

          <div className="h-[260px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={compareData} margin={{ top: 10, right: 16, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" vertical={false} />
                <XAxis dataKey="name" tick={{ fill: '#94A3B8', fontSize: 11 }} axisLine={{ stroke: '#334155' }} />
                <YAxis tick={{ fill: '#94A3B8', fontSize: 11 }} tickFormatter={(v) => `₹${v}`} axisLine={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0F172A',
                    borderColor: '#334155',
                    borderRadius: '12px',
                    fontSize: '12px',
                  }}
                  formatter={(v) => formatInr(v)}
                />
                <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '6px' }} />
                <Bar dataKey="Material" stackId="a" fill="#38BDF8" radius={[0, 0, 0, 0]} />
                <Bar dataKey="Conversion" stackId="a" fill="#F59E0B" />
                <Bar dataKey="Tooling" stackId="a" fill="#A78BFA" />
                <Bar dataKey="Commercial" stackId="a" fill="#E31837" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="grid grid-cols-3 sm:grid-cols-6 gap-2 mt-3 pt-3 border-t border-slate-800/80">
            {bucketData.map((item) => (
              <div key={item.name} className="bg-slate-900/70 rounded-xl p-2 border border-slate-800/70">
                <div className="flex items-center gap-1.5 text-[10px] text-slate-400 truncate">
                  <span className="w-2 h-2 rounded-full shrink-0" style={{ backgroundColor: item.color }} />
                  {item.name}
                </div>
                <div className="font-mono text-xs font-semibold text-white mt-0.5">
                  {formatInr(item.value)}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="xl:col-span-5 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
                <SlidersHorizontal className="w-4 h-4 text-sky-400" />
                Live Cost-Engineer What-If Simulator
              </h3>
              <button
                onClick={onResetSim}
                className="inline-flex items-center gap-1 text-[11px] text-slate-400 hover:text-white bg-slate-800/80 hover:bg-slate-700 px-2.5 py-1 rounded-lg transition cursor-pointer"
              >
                <RotateCcw className="w-3 h-3" /> Reset
              </button>
            </div>

            <div className="space-y-3.5">
              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300">Commodity Rate ({shouldCost.material_code})</span>
                  <span className="font-mono font-semibold text-sky-300">
                    ₹{simParams.material_rate_override ?? shouldCost.material_rate_inr_kg}/kg
                  </span>
                </div>
                <input
                  type="range"
                  min={Math.max(40, Math.round(shouldCost.material_rate_inr_kg * 0.65))}
                  max={Math.round(shouldCost.material_rate_inr_kg * 1.45)}
                  step="1"
                  value={simParams.material_rate_override ?? shouldCost.material_rate_inr_kg}
                  onChange={(e) => onSimChange('material_rate_override', Number(e.target.value))}
                  className="w-full accent-sky-400 cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300">Process Scrap / Runner / Flash %</span>
                  <span className="font-mono font-semibold text-amber-300">{simParams.scrap_pct}%</span>
                </div>
                <input
                  type="range"
                  min="2"
                  max="35"
                  step="0.5"
                  value={simParams.scrap_pct}
                  onChange={(e) => onSimChange('scrap_pct', Number(e.target.value))}
                  className="w-full accent-amber-400 cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300">Annual Program Volume</span>
                  <span className="font-mono font-semibold text-emerald-300">
                    {Number(simParams.annual_volume).toLocaleString('en-IN')} pcs/yr
                  </span>
                </div>
                <input
                  type="range"
                  min="15000"
                  max="250000"
                  step="5000"
                  value={simParams.annual_volume}
                  onChange={(e) => onSimChange('annual_volume', Number(e.target.value))}
                  className="w-full accent-emerald-400 cursor-pointer"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-slate-300">Plant OEE</span>
                    <span className="font-mono text-violet-300">{simParams.oee_pct_override ?? shouldCost.assumptions.oee_pct}%</span>
                  </div>
                  <input
                    type="range"
                    min="65"
                    max="95"
                    step="1"
                    value={simParams.oee_pct_override ?? shouldCost.assumptions.oee_pct}
                    onChange={(e) => onSimChange('oee_pct_override', Number(e.target.value))}
                    className="w-full accent-violet-400 cursor-pointer"
                  />
                </div>
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-slate-300">Fair Margin</span>
                    <span className="font-mono text-rose-300">{simParams.margin_pct_override ?? shouldCost.assumptions.margin_pct}%</span>
                  </div>
                  <input
                    type="range"
                    min="5"
                    max="18"
                    step="0.5"
                    value={simParams.margin_pct_override ?? shouldCost.assumptions.margin_pct}
                    onChange={(e) => onSimChange('margin_pct_override', Number(e.target.value))}
                    className="w-full accent-[#E31837] cursor-pointer"
                  />
                </div>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-800/80 grid grid-cols-3 gap-2 text-center">
            <div className="bg-slate-900/70 rounded-xl p-2 border border-slate-800">
              <div className="text-[10px] text-slate-400">Gross Wt</div>
              <div className="font-mono text-xs font-semibold text-white">{shouldCost.assumptions.gross_weight_kg} kg</div>
            </div>
            <div className="bg-slate-900/70 rounded-xl p-2 border border-slate-800">
              <div className="text-[10px] text-slate-400">Scrap Credit</div>
              <div className="font-mono text-xs font-semibold text-emerald-400">{formatInr(b.scrap_credit_inr)}</div>
            </div>
            <div className="bg-slate-900/70 rounded-xl p-2 border border-slate-800">
              <div className="text-[10px] text-slate-400">Tooling Capex</div>
              <div className="font-mono text-xs font-semibold text-violet-300">
                ₹{(shouldCost.assumptions.tooling_cost_inr / 1e5).toFixed(1)}L
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800/80 bg-[#111A2E] flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Cog className="w-4 h-4 text-amber-400" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
              Inspectable Operation-by-Operation Process Routing ({shouldCost.cluster_name})
            </span>
          </div>
          <span className="text-[11px] text-slate-400">
            Click any machine, cycle time, or cavity count to override &amp; recalculate ZBC live
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-800 text-[10px] font-mono uppercase text-slate-400 bg-slate-900/50">
                <th className="py-2.5 px-3">Op</th>
                <th className="py-2.5 px-3">Operation &amp; Engineering Rationale</th>
                <th className="py-2.5 px-3">Machine (Company DNA)</th>
                <th className="py-2.5 px-3 text-right">MHR (₹/hr)</th>
                <th className="py-2.5 px-3 text-right">Cycle (s)</th>
                <th className="py-2.5 px-3 text-right">Cav</th>
                <th className="py-2.5 px-3 text-right">Machine ₹</th>
                <th className="py-2.5 px-3 text-right">Labor+Setup ₹</th>
                <th className="py-2.5 px-3 text-right">Total Op ₹</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70 text-xs">
              {shouldCost.operations.map((op, idx) => (
                <tr key={idx} className="hover:bg-slate-800/30 transition">
                  <td className="py-2.5 px-3 font-mono font-semibold text-sky-400">{op.op_no}</td>
                  <td className="py-2.5 px-3">
                    <div className="font-medium text-slate-100">{op.name}</div>
                    {op.rationale && (
                      <div className="text-[11px] text-slate-400 mt-0.5 max-w-md">{op.rationale}</div>
                    )}
                  </td>
                  <td className="py-2.5 px-3">
                    <select
                      value={op.machine_code}
                      onChange={(e) => onOpChange(idx, 'machine_code', e.target.value)}
                      className="bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-xs text-slate-200 focus:outline-none focus:border-sky-400 max-w-[210px]"
                    >
                      {machineOptions.map(([code, m]) => (
                        <option key={code} value={code}>
                          {m.name} (₹{m.mhr_inr}/hr)
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="py-2.5 px-3 text-right font-mono text-slate-300">
                    {formatInrShort(op.mhr_inr)}
                  </td>
                  <td className="py-2.5 px-3 text-right">
                    <input
                      type="number"
                      min="1"
                      step="1"
                      value={op.cycle_time_sec}
                      onChange={(e) => onOpChange(idx, 'cycle_time_sec', Math.max(1, Number(e.target.value)))}
                      className="w-16 text-right font-mono bg-slate-900 border border-slate-700 rounded-md px-1.5 py-0.5 text-amber-300 focus:outline-none focus:border-amber-400"
                    />
                  </td>
                  <td className="py-2.5 px-3 text-right">
                    <input
                      type="number"
                      min="1"
                      max="16"
                      step="1"
                      value={op.cavities}
                      onChange={(e) => onOpChange(idx, 'cavities', Math.max(1, Number(e.target.value)))}
                      className="w-12 text-right font-mono bg-slate-900 border border-slate-700 rounded-md px-1.5 py-0.5 text-sky-300 focus:outline-none focus:border-sky-400"
                    />
                  </td>
                  <td className="py-2.5 px-3 text-right font-mono text-slate-300">{formatInr(op.machine_cost_inr)}</td>
                  <td className="py-2.5 px-3 text-right font-mono text-slate-400">
                    {formatInr(op.labor_cost_inr + op.setup_cost_inr)}
                  </td>
                  <td className="py-2.5 px-3 text-right font-mono font-semibold text-white">
                    {formatInr(op.total_cost_inr)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {(shouldCost.bought_out_components || []).length > 0 && (
          <div className="px-4 py-3 bg-slate-900/60 border-t border-slate-800/80 flex flex-wrap items-center gap-3">
            <span className="inline-flex items-center gap-1.5 text-[11px] font-mono uppercase text-indigo-300">
              <Package className="w-3.5 h-3.5" /> Bought-Out / Job-Work Child Parts:
            </span>
            {shouldCost.bought_out_components.map((bop, i) => (
              <span
                key={i}
                className="text-xs px-2.5 py-1 rounded-lg bg-indigo-500/10 border border-indigo-500/25 text-indigo-200 font-mono"
              >
                {bop.name} ({bop.qty} × ₹{bop.unit_cost_inr}) = <strong>{formatInr(bop.total_inr)}</strong>
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
