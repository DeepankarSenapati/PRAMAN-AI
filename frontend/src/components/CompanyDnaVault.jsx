import React, { useState } from 'react';
import {
  CheckCircle2,
  Database,
  Download,
  Factory,
  Layers,
  RotateCcw,
  Save,
  ShieldCheck,
} from 'lucide-react';

export default function CompanyDnaVault({ dna, onSave, onReset }) {
  const [draft, setDraft] = useState(() => structuredClone(dna));
  const [selectedCluster, setSelectedCluster] = useState('chakan_pune');
  const [saving, setSaving] = useState(false);
  const [savedToast, setSavedToast] = useState(false);

  if (!draft) return null;

  const cluster = draft.clusters[selectedCluster] || Object.values(draft.clusters)[0];

  const updateClusterField = (field, val) => {
    setDraft((prev) => ({
      ...prev,
      clusters: {
        ...prev.clusters,
        [selectedCluster]: {
          ...prev.clusters[selectedCluster],
          [field]: Number(val),
        },
      },
    }));
  };

  const updateMhr = (machineCode, val) => {
    setDraft((prev) => ({
      ...prev,
      clusters: {
        ...prev.clusters,
        [selectedCluster]: {
          ...prev.clusters[selectedCluster],
          machine_hour_rates: {
            ...prev.clusters[selectedCluster].machine_hour_rates,
            [machineCode]: {
              ...prev.clusters[selectedCluster].machine_hour_rates[machineCode],
              mhr_inr: Number(val),
            },
          },
        },
      },
    }));
  };

  const updateMaterial = (matCode, field, val) => {
    setDraft((prev) => ({
      ...prev,
      materials: {
        ...prev.materials,
        [matCode]: {
          ...prev.materials[matCode],
          [field]: Number(val),
        },
      },
    }));
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await onSave(draft);
      setSavedToast(true);
      setTimeout(() => setSavedToast(false), 2500);
    } finally {
      setSaving(false);
    }
  };

  const handleReset = async () => {
    const fresh = await onReset();
    setDraft(structuredClone(fresh));
  };

  const exportJson = () => {
    const blob = new Blob([JSON.stringify(draft, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `mahindra-company-dna-${draft.version}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-4">
      <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Database className="w-5 h-5 text-[#E31837]" />
            <h2 className="text-base font-bold text-white">Mahindra Sovereign &ldquo;Company DNA&rdquo; Vault</h2>
            <span className="inline-flex items-center gap-1 text-[11px] font-mono px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
              <ShieldCheck className="w-3.5 h-3.5" /> 100% LOCAL JSON • ZERO CLOUD TENANCY
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Proprietary Indian plant cluster Machine Hour Rates (MHRs), commodity steel/aluminum/copper indices, and commercial guardrails. Any edit instantly recalibrates the deterministic ZBC engine across all RFQs.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={exportJson}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 transition cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" /> Export DNA JSON
          </button>
          <button
            onClick={handleReset}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 transition cursor-pointer"
          >
            <RotateCcw className="w-3.5 h-3.5" /> Reset Defaults
          </button>
          <button
            onClick={handleSave}
            disabled={saving}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#E31837] hover:bg-[#c81530] text-xs font-semibold text-white shadow-lg shadow-[#E31837]/20 transition cursor-pointer"
          >
            {savedToast ? <CheckCircle2 className="w-4 h-4" /> : <Save className="w-4 h-4" />}
            {savedToast ? 'Saved Locally!' : saving ? 'Saving...' : 'Save Company DNA'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        <div className="xl:col-span-5 bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex items-center gap-2">
            <Layers className="w-4 h-4 text-sky-400" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
              India Landed Raw Material Commodity Indices
            </span>
          </div>
          <div className="divide-y divide-slate-800/70">
            {Object.values(draft.materials).map((mat) => (
              <div key={mat.code} className="p-3.5 flex items-center justify-between gap-3 hover:bg-slate-800/20">
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs font-bold text-sky-300">{mat.code}</span>
                    <span className="text-xs text-slate-200 truncate">{mat.name}</span>
                  </div>
                  <div className="text-[11px] text-slate-500 mt-0.5">{mat.index_source}</div>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <div>
                    <label className="block text-[9px] font-mono uppercase text-slate-400">₹/kg</label>
                    <input
                      type="number"
                      value={mat.rate_inr_kg}
                      onChange={(e) => updateMaterial(mat.code, 'rate_inr_kg', e.target.value)}
                      className="w-20 font-mono text-xs text-right bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-emerald-300 focus:outline-none focus:border-sky-400"
                    />
                  </div>
                  <div>
                    <label className="block text-[9px] font-mono uppercase text-slate-400">Scrap Rec%</label>
                    <input
                      type="number"
                      value={mat.scrap_recovery_pct}
                      onChange={(e) => updateMaterial(mat.code, 'scrap_recovery_pct', e.target.value)}
                      className="w-16 font-mono text-xs text-right bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-amber-300 focus:outline-none focus:border-sky-400"
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="xl:col-span-7 bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden flex flex-col">
          <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Factory className="w-4 h-4 text-amber-400" />
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
                Cluster Machine Hour Rates (MHR) &amp; Overhead DNA
              </span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {Object.values(draft.clusters).map((c) => (
                <button
                  key={c.id}
                  onClick={() => setSelectedCluster(c.id)}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-medium transition cursor-pointer ${
                    selectedCluster === c.id
                      ? 'bg-[#E31837] text-white'
                      : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                  }`}
                >
                  {c.name.split(' ')[0]}
                </button>
              ))}
            </div>
          </div>

          <div className="p-4 border-b border-slate-800/80 bg-slate-900/40 grid grid-cols-2 sm:grid-cols-5 gap-3">
            {[
              { label: 'Labor ₹/hr', key: 'labor_rate_inr_hr' },
              { label: 'Power ₹/kWh', key: 'power_tariff_inr_kwh' },
              { label: 'Overhead %', key: 'factory_overhead_pct' },
              { label: 'SG&A %', key: 'sga_pct' },
              { label: 'Target Margin %', key: 'target_supplier_margin_pct' },
            ].map((item) => (
              <div key={item.key}>
                <label className="block text-[10px] font-mono uppercase text-slate-400 mb-1">
                  {item.label}
                </label>
                <input
                  type="number"
                  step="0.1"
                  value={cluster[item.key]}
                  onChange={(e) => updateClusterField(item.key, e.target.value)}
                  className="w-full font-mono text-xs bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white focus:outline-none focus:border-sky-400"
                />
              </div>
            ))}
          </div>

          <div className="p-4 grid grid-cols-1 md:grid-cols-2 gap-2.5 max-h-[430px] overflow-y-auto">
            {Object.entries(cluster.machine_hour_rates).map(([code, m]) => (
              <div
                key={code}
                className="flex items-center justify-between gap-2 p-2.5 rounded-xl bg-slate-900/70 border border-slate-800/80"
              >
                <div className="min-w-0">
                  <div className="text-xs font-medium text-slate-200 truncate">{m.name}</div>
                  <div className="font-mono text-[10px] text-slate-500">
                    {code} • {m.process}
                  </div>
                </div>
                <div className="flex items-center gap-1 shrink-0">
                  <span className="text-[11px] font-mono text-slate-400">₹</span>
                  <input
                    type="number"
                    step="10"
                    value={m.mhr_inr}
                    onChange={(e) => updateMhr(code, e.target.value)}
                    className="w-20 font-mono text-xs text-right bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-amber-300 focus:outline-none focus:border-amber-400"
                  />
                  <span className="text-[10px] font-mono text-slate-500">/hr</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
