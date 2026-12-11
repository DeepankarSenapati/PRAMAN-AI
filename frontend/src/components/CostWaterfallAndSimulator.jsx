import React, { useRef, useState } from 'react';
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
  AlertTriangle,
  Calculator,
  CheckCircle2,
  Cog,
  FileSpreadsheet,
  Info,
  Package,
  RotateCcw,
  SlidersHorizontal,
  Upload,
} from 'lucide-react';
import { formatInr, formatInrShort, formatUnitValue } from '../api.js';

const SLIDER_ACCENT = {
  sky: 'accent-sky-400 text-sky-300',
  cyan: 'accent-cyan-400 text-cyan-300',
  amber: 'accent-amber-400 text-amber-300',
  emerald: 'accent-emerald-400 text-emerald-300',
  violet: 'accent-violet-400 text-violet-300',
  rose: 'accent-[#E31837] text-rose-300',
};

const TONE_CLASS = {
  sky: 'text-sky-300',
  emerald: 'text-emerald-400',
  amber: 'text-amber-300',
  rose: 'text-rose-400',
  violet: 'text-violet-300',
};

export default function CostWaterfallAndSimulator({
  pack,
  shouldCost,
  quoteAnalysis,
  simParams,
  onSimChange,
  onLineItemChange,
  onResetSim,
  onExportBoq,
  onImportBoq,
  dna,
  clusterId,
  isRecalculating,
}) {
  const fileRef = useRef(null);
  const [importMsg, setImportMsg] = useState(null);

  if (!shouldCost || !pack) return null;

  const bl = pack.bucket_labels || { b1: 'Bucket 1', b2: 'Bucket 2', b3: 'Bucket 3', b4: 'Bucket 4' };
  const cb = shouldCost.compare_buckets || { b1: 0, b2: 0, b3: 0, b4: 0 };
  const unitSym = shouldCost.unit_symbol || pack.primary_unit_label || '₹';
  const unitDec = shouldCost.unit_decimals ?? 2;

  const cluster = dna?.clusters?.[clusterId] || (dna?.clusters ? Object.values(dna.clusters)[0] : null);
  const rateOptions = cluster?.rates ? Object.entries(cluster.rates) : [];

  const compareData = [
    {
      name: `${pack.code} ZBC`,
      [bl.b1]: cb.b1,
      [bl.b2]: cb.b2,
      [bl.b3]: cb.b3,
      [bl.b4]: cb.b4,
    },
    ...(quoteAnalysis?.quotes || []).map((q) => ({
      name: q.vendor_name.split(' ').slice(0, 2).join(' '),
      [bl.b1]: q.bucket_comparison.b1.quoted,
      [bl.b2]: q.bucket_comparison.b2.quoted,
      [bl.b3]: q.bucket_comparison.b3.quoted,
      [bl.b4]: q.bucket_comparison.b4.quoted,
    })),
  ];

  const handleBoqUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file || !onImportBoq) return;
    try {
      const count = await onImportBoq(file);
      setImportMsg(`Imported ${count} BOQ line items`);
      setTimeout(() => setImportMsg(null), 3000);
    } catch (err) {
      setImportMsg(`Import error: ${err.message}`);
    } finally {
      e.target.value = '';
    }
  };

  return (
    <div className="space-y-4">
      {/* Row 1: Stacked Chart + Live What-If Simulator */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        <div className="xl:col-span-7 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4 flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
                <Calculator className="w-4 h-4 text-emerald-400" />
                Deterministic {pack.code} Should-Cost vs. {pack.entity_labels?.vendor_plural || 'Bids'} ({unitSym})
              </h3>
              <p className="text-[11px] text-slate-400 mt-0.5">
                100% deterministic Python math kernel — zero LLM arithmetic hallucination.
              </p>
            </div>
            {isRecalculating && (
              <span className="text-[10px] font-mono text-sky-400 animate-pulse">RECALCULATING...</span>
            )}
          </div>

          <div className="h-[260px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={compareData} margin={{ top: 10, right: 16, left: 4, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" vertical={false} />
                <XAxis dataKey="name" tick={{ fill: '#94A3B8', fontSize: 11 }} axisLine={{ stroke: '#334155' }} />
                <YAxis
                  tick={{ fill: '#94A3B8', fontSize: 11 }}
                  tickFormatter={(v) => `₹${v}`}
                  axisLine={false}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0F172A',
                    borderColor: '#334155',
                    borderRadius: '12px',
                    fontSize: '12px',
                  }}
                  formatter={(v) => formatUnitValue(v, unitSym, unitDec)}
                />
                <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '6px' }} />
                <Bar dataKey={bl.b1} stackId="a" fill="#38BDF8" />
                <Bar dataKey={bl.b2} stackId="a" fill="#F59E0B" />
                <Bar dataKey={bl.b3} stackId="a" fill="#A78BFA" />
                <Bar dataKey={bl.b4} stackId="a" fill="#E31837" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2 mt-3 pt-3 border-t border-slate-800/80">
            {(shouldCost.detailed_buckets || []).map((item) => (
              <div key={item.key || item.name} className="bg-slate-900/70 rounded-xl p-2 border border-slate-800/70">
                <div className="flex items-center gap-1.5 text-[10px] text-slate-400 truncate" title={item.name}>
                  <span className="w-2 h-2 rounded-full shrink-0" style={{ backgroundColor: item.color }} />
                  <span className="truncate">{item.name}</span>
                </div>
                <div className="font-mono text-xs font-semibold text-white mt-0.5 truncate">
                  {formatInr(item.value, unitDec)}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Dynamic Pack-Driven What-If Simulator */}
        <div className="xl:col-span-5 bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
                <SlidersHorizontal className="w-4 h-4 text-sky-400" />
                Live {pack.short_name} What-If Simulator
              </h3>
              <button
                onClick={onResetSim}
                className="inline-flex items-center gap-1 text-[11px] text-slate-400 hover:text-white bg-slate-800/80 hover:bg-slate-700 px-2.5 py-1 rounded-lg transition cursor-pointer"
              >
                <RotateCcw className="w-3 h-3" /> Reset
              </button>
            </div>

            <div className="space-y-3">
              {(pack.sliders_config || []).map((sl) => {
                const rawVal =
                  simParams?.[sl.key] !== undefined && simParams?.[sl.key] !== null
                    ? simParams[sl.key]
                    : shouldCost.assumptions?.[sl.assumption_key] ?? sl.min;
                const val = Number(rawVal);
                const accentPair = SLIDER_ACCENT[sl.color] || SLIDER_ACCENT.sky;
                const [accentCls, textCls] = accentPair.split(' ');
                return (
                  <div key={sl.key}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-slate-300">{sl.label}</span>
                      <span className={`font-mono font-semibold ${textCls}`}>
                        {sl.unit.startsWith('₹') ? `₹${val.toLocaleString('en-IN')}${sl.unit.slice(1)}` : `${val.toLocaleString('en-IN')} ${sl.unit}`}
                      </span>
                    </div>
                    <input
                      type="range"
                      min={sl.min}
                      max={sl.max}
                      step={sl.step}
                      value={Math.min(sl.max, Math.max(sl.min, val))}
                      onChange={(e) => onSimChange(sl.key, Number(e.target.value))}
                      className={`w-full ${accentCls} cursor-pointer`}
                    />
                  </div>
                );
              })}
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-800/80 grid grid-cols-3 gap-2 text-center">
            {(shouldCost.summary_tiles || []).map((tile, idx) => (
              <div key={idx} className="bg-slate-900/70 rounded-xl p-2 border border-slate-800">
                <div className="text-[10px] text-slate-400 truncate">{tile.label}</div>
                <div className={`font-mono text-xs font-semibold mt-0.5 truncate ${TONE_CLASS[tile.tone] || 'text-white'}`}>
                  {tile.value}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Row 2: Deterministic Domain Audit & SOP Compliance Checks */}
      {(shouldCost.audit_checks || []).length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {shouldCost.audit_checks.map((chk, i) => {
            const isPass = chk.status === 'PASS';
            const isWarn = chk.status === 'WARN';
            return (
              <div
                key={i}
                className={`rounded-2xl p-3.5 border flex items-start gap-2.5 ${
                  isWarn
                    ? 'bg-amber-950/25 border-amber-500/35'
                    : isPass
                    ? 'bg-emerald-950/20 border-emerald-500/30'
                    : 'bg-[#0E1525] border-slate-800/90'
                }`}
              >
                {isWarn ? (
                  <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                ) : isPass ? (
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                ) : (
                  <Info className="w-4 h-4 text-sky-400 shrink-0 mt-0.5" />
                )}
                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-white leading-snug">{chk.title}</span>
                    {chk.impact_text && (
                      <span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-slate-900 text-sky-300 border border-slate-700 shrink-0">
                        {chk.impact_text}
                      </span>
                    )}
                  </div>
                  <p className="text-[11px] text-slate-400 mt-1 leading-relaxed">{chk.detail}</p>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Row 3: Inspectable Inline-Editable Line-Item BOQ / Routing Table + CSV/Excel Tools */}
      <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800/80 bg-[#111A2E] flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Cog className="w-4 h-4 text-amber-400" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
              {pack.entity_labels?.line_items_title || 'Inspectable Line-Item Cost Build-Up'} ({shouldCost.cluster_name})
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {importMsg && (
              <span className="font-mono text-[11px] text-emerald-300 bg-emerald-500/15 border border-emerald-500/30 px-2 py-0.5 rounded-lg">
                {importMsg}
              </span>
            )}
            <input
              ref={fileRef}
              type="file"
              accept=".csv,.xlsx,.xlsm"
              onChange={handleBoqUpload}
              className="hidden"
            />
            <button
              onClick={() => fileRef.current?.click()}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-[11px] font-medium text-sky-300 border border-slate-700 transition cursor-pointer"
            >
              <Upload className="w-3 h-3" /> Import BOQ CSV/XLSX
            </button>
            <button
              onClick={() => onExportBoq && onExportBoq('xlsx')}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-[11px] font-medium text-emerald-300 border border-slate-700 transition cursor-pointer"
            >
              <FileSpreadsheet className="w-3 h-3" /> Export Audit .XLSX
            </button>
            <button
              onClick={() => onExportBoq && onExportBoq('csv')}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-[11px] font-medium text-slate-300 border border-slate-700 transition cursor-pointer"
            >
              .CSV
            </button>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-800 text-[10px] font-mono uppercase text-slate-400 bg-slate-900/50">
                <th className="py-2.5 px-3">Code</th>
                <th className="py-2.5 px-3">Line Item &amp; Engineering Rationale</th>
                <th className="py-2.5 px-3">DNA Rate / Resource</th>
                <th className="py-2.5 px-3 text-right">DNA Rate (₹)</th>
                <th className="py-2.5 px-3 text-right">Qty / Cycle</th>
                <th className="py-2.5 px-3 text-right">Factor</th>
                <th className="py-2.5 px-3 text-right">Line Total (₹)</th>
                <th className="py-2.5 px-3 text-right">Unit Impact</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70 text-xs">
              {(shouldCost.line_items || []).map((li, idx) => (
                <tr key={idx} className="hover:bg-slate-800/30 transition">
                  <td className="py-2.5 px-3 font-mono font-semibold text-sky-400 whitespace-nowrap">{li.code}</td>
                  <td className="py-2.5 px-3">
                    <div className="font-medium text-slate-100">{li.name}</div>
                    {li.rationale && (
                      <div className="text-[11px] text-slate-400 mt-0.5 max-w-md">{li.rationale}</div>
                    )}
                  </td>
                  <td className="py-2.5 px-3">
                    {rateOptions.length > 0 ? (
                      <select
                        value={li.rate_code}
                        onChange={(e) => onLineItemChange(idx, 'rate_code', e.target.value)}
                        className="bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-xs text-slate-200 focus:outline-none focus:border-sky-400 max-w-[225px]"
                      >
                        {rateOptions.map(([code, r]) => (
                          <option key={code} value={code}>
                            {r.name} (₹{Number(r.rate_inr).toLocaleString('en-IN')}/{r.unit})
                          </option>
                        ))}
                      </select>
                    ) : (
                      <span className="font-mono text-slate-300">{li.rate_name}</span>
                    )}
                  </td>
                  <td className="py-2.5 px-3 text-right font-mono text-slate-300 whitespace-nowrap">
                    {formatInrShort(li.rate_inr)}/{li.unit}
                  </td>
                  <td className="py-2.5 px-3 text-right">
                    <input
                      type="number"
                      min="0"
                      step="any"
                      value={li.qty}
                      onChange={(e) => onLineItemChange(idx, 'qty', Math.max(0, Number(e.target.value)))}
                      className="w-24 text-right font-mono bg-slate-900 border border-slate-700 rounded-md px-1.5 py-0.5 text-amber-300 focus:outline-none focus:border-amber-400"
                    />
                  </td>
                  <td className="py-2.5 px-3 text-right">
                    <input
                      type="number"
                      min="0.1"
                      step="0.1"
                      value={li.factor}
                      onChange={(e) => onLineItemChange(idx, 'factor', Math.max(0.1, Number(e.target.value)))}
                      className="w-16 text-right font-mono bg-slate-900 border border-slate-700 rounded-md px-1.5 py-0.5 text-sky-300 focus:outline-none focus:border-sky-400"
                    />
                  </td>
                  <td className="py-2.5 px-3 text-right font-mono font-semibold text-white whitespace-nowrap">
                    {formatInrShort(li.total_inr)}
                  </td>
                  <td className="py-2.5 px-3 text-right font-mono text-emerald-300 whitespace-nowrap">
                    {formatUnitValue(li.unit_impact, unitSym, unitDec)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {(shouldCost.sub_items || []).length > 0 && (
          <div className="px-4 py-3 bg-slate-900/60 border-t border-slate-800/80 flex flex-wrap items-center gap-2.5">
            <span className="inline-flex items-center gap-1.5 text-[11px] font-mono uppercase text-indigo-300">
              <Package className="w-3.5 h-3.5" /> Adjustments, Deductions &amp; Secondary Items:
            </span>
            {shouldCost.sub_items.map((sub, i) => {
              const isCredit = sub.total_inr < 0 || sub.kind === 'deduction' || sub.kind === 'rejected';
              return (
                <span
                  key={i}
                  className={`text-[11px] px-2.5 py-1 rounded-lg border font-mono ${
                    isCredit
                      ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-200'
                      : 'bg-indigo-500/10 border-indigo-500/25 text-indigo-200'
                  }`}
                >
                  {sub.name} ({sub.qty} × ₹{Number(sub.unit_cost_inr).toLocaleString('en-IN')}) ={' '}
                  <strong>{formatInrShort(sub.total_inr)}</strong>
                </span>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
