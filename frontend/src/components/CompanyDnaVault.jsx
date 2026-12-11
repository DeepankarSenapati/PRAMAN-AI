import React, { useEffect, useRef, useState } from 'react';
import {
  CheckCircle2,
  Database,
  Download,
  Factory,
  FileSpreadsheet,
  Layers,
  RotateCcw,
  Save,
  ShieldCheck,
  Upload,
} from 'lucide-react';
import { getDnaExportUrl, importPackDnaSpreadsheet } from '../api.js';

export default function CompanyDnaVault({ pack, dna, onSave, onReset, onDnaReplaced }) {
  const [draft, setDraft] = useState(() => (dna ? structuredClone(dna) : null));
  const [selectedCluster, setSelectedCluster] = useState('');
  const [saving, setSaving] = useState(false);
  const [toast, setToast] = useState(null);
  const fileRef = useRef(null);

  useEffect(() => {
    if (dna) {
      setDraft(structuredClone(dna));
      const keys = Object.keys(dna.clusters || {});
      if (keys.length && (!selectedCluster || !dna.clusters[selectedCluster])) {
        setSelectedCluster(keys[0]);
      }
    }
  }, [dna, pack?.id]);

  if (!draft || !pack) return null;

  const cluster = draft.clusters[selectedCluster] || Object.values(draft.clusters)[0];
  const clusterId = cluster?.id || selectedCluster;

  const numericClusterFields = Object.entries(cluster || {}).filter(
    ([k, v]) => typeof v === 'number' && !k.startsWith('_')
  );

  const updateClusterField = (field, val) => {
    setDraft((prev) => ({
      ...prev,
      clusters: {
        ...prev.clusters,
        [clusterId]: {
          ...prev.clusters[clusterId],
          [field]: Number(val),
        },
      },
    }));
  };

  const updateRate = (rateCode, val) => {
    setDraft((prev) => ({
      ...prev,
      clusters: {
        ...prev.clusters,
        [clusterId]: {
          ...prev.clusters[clusterId],
          rates: {
            ...prev.clusters[clusterId].rates,
            [rateCode]: {
              ...prev.clusters[clusterId].rates[rateCode],
              rate_inr: Number(val),
            },
          },
        },
      },
    }));
  };

  const updateIndex = (idxCode, field, val) => {
    setDraft((prev) => ({
      ...prev,
      indices: {
        ...prev.indices,
        [idxCode]: {
          ...prev.indices[idxCode],
          [field]: Number(val),
        },
      },
    }));
  };

  const showToast = (msg) => {
    setToast(msg);
    setTimeout(() => setToast(null), 2800);
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await onSave(draft);
      showToast('DNA Vault saved locally & ZBC recalibrated!');
    } finally {
      setSaving(false);
    }
  };

  const handleReset = async () => {
    const fresh = await onReset();
    setDraft(structuredClone(fresh));
    showToast('DNA Vault reset to verified defaults');
  };

  const handleImportSpreadsheet = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const res = await importPackDnaSpreadsheet(pack.id, file);
      setDraft(structuredClone(res.dna));
      if (onDnaReplaced) onDnaReplaced(res.dna);
      const s = res.stats || {};
      showToast(`Imported: ${s.indices_updated || 0} indices, ${s.rates_updated || 0} rates updated!`);
    } catch (err) {
      showToast(`Import failed: ${err.message}`);
    } finally {
      e.target.value = '';
    }
  };

  const exportJson = () => {
    const blob = new Blob([JSON.stringify(draft, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${pack.code}-DNA-${draft.version || 'local'}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const prettyLabel = (key) =>
    key
      .replace(/_inr_/g, ' ₹/')
      .replace(/_pct$/g, ' %')
      .replace(/_/g, ' ')
      .replace(/\b\w/g, (c) => c.toUpperCase());

  return (
    <div className="space-y-4">
      <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <Database className="w-5 h-5 text-[#E31837]" />
            <h2 className="text-base font-bold text-white">
              {pack.code} Sovereign &ldquo;Company DNA&rdquo; Vault — {pack.mahindra_entity}
            </h2>
            <span className="inline-flex items-center gap-1 text-[11px] font-mono px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
              <ShieldCheck className="w-3.5 h-3.5" /> ISOLATED LOCAL JSON • ZERO CLOUD
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            {draft.organization}. Edit any commodity index, regional rate, power tariff, or OH&amp;P guardrail — or import/export Excel (.xlsx) &amp; CSV rate books for instant deterministic recalculation.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {toast && (
            <span className="font-mono text-[11px] px-2.5 py-1 rounded-lg bg-emerald-500/15 text-emerald-300 border border-emerald-500/35">
              {toast}
            </span>
          )}
          <input
            ref={fileRef}
            type="file"
            accept=".xlsx,.xlsm,.csv"
            onChange={handleImportSpreadsheet}
            className="hidden"
          />
          <button
            onClick={() => fileRef.current?.click()}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-medium text-sky-300 transition cursor-pointer"
          >
            <Upload className="w-3.5 h-3.5" /> Import .XLSX / .CSV
          </button>
          <a
            href={getDnaExportUrl(pack.id, 'xlsx')}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-medium text-emerald-300 transition"
          >
            <FileSpreadsheet className="w-3.5 h-3.5" /> Export .XLSX
          </a>
          <button
            onClick={exportJson}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 transition cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" /> JSON
          </button>
          <button
            onClick={handleReset}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 transition cursor-pointer"
          >
            <RotateCcw className="w-3.5 h-3.5" /> Reset
          </button>
          <button
            onClick={handleSave}
            disabled={saving}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#E31837] hover:bg-[#c81530] text-xs font-semibold text-white shadow-lg shadow-[#E31837]/20 transition cursor-pointer"
          >
            {saving ? <CheckCircle2 className="w-4 h-4 animate-pulse" /> : <Save className="w-4 h-4" />}
            {saving ? 'Saving...' : 'Save DNA'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        {/* Left: Commodity / Material / Part Indices */}
        <div className="xl:col-span-5 bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex items-center gap-2">
            <Layers className="w-4 h-4 text-sky-400" />
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
              {pack.entity_labels?.dna_indices_title || 'India Landed Rate Indices'}
            </span>
          </div>
          <div className="divide-y divide-slate-800/70 max-h-[560px] overflow-y-auto">
            {Object.values(draft.indices || {}).map((idxItem) => {
              const extraField =
                idxItem.sop_wastage_cap_pct !== undefined
                  ? { key: 'sop_wastage_cap_pct', label: 'SOP Cap%' }
                  : idxItem.scrap_recovery_pct !== undefined
                  ? { key: 'scrap_recovery_pct', label: 'Scrap Rec%' }
                  : null;
              return (
                <div key={idxItem.code} className="p-3.5 flex items-center justify-between gap-3 hover:bg-slate-800/20">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-bold text-sky-300">{idxItem.code}</span>
                      <span className="text-xs text-slate-200 truncate" title={idxItem.name}>
                        {idxItem.name}
                      </span>
                    </div>
                    <div className="text-[11px] text-slate-500 mt-0.5 truncate">{idxItem.index_source}</div>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <div>
                      <label className="block text-[9px] font-mono uppercase text-slate-400">
                        ₹/{idxItem.unit}
                      </label>
                      <input
                        type="number"
                        step="any"
                        value={idxItem.rate_inr}
                        onChange={(e) => updateIndex(idxItem.code, 'rate_inr', e.target.value)}
                        className="w-24 font-mono text-xs text-right bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-emerald-300 focus:outline-none focus:border-sky-400"
                      />
                    </div>
                    {extraField && (
                      <div>
                        <label className="block text-[9px] font-mono uppercase text-slate-400">
                          {extraField.label}
                        </label>
                        <input
                          type="number"
                          step="0.5"
                          value={idxItem[extraField.key]}
                          onChange={(e) => updateIndex(idxItem.code, extraField.key, e.target.value)}
                          className="w-16 font-mono text-xs text-right bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-amber-300 focus:outline-none focus:border-sky-400"
                        />
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right: Cluster Overheads + Execution Rates */}
        <div className="xl:col-span-7 bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden flex flex-col">
          <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Factory className="w-4 h-4 text-amber-400" />
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
                {pack.entity_labels?.dna_rates_title || 'Cluster Execution Rates & Overheads'}
              </span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {Object.values(draft.clusters || {}).map((c) => (
                <button
                  key={c.id}
                  onClick={() => setSelectedCluster(c.id)}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-medium transition cursor-pointer ${
                    clusterId === c.id
                      ? 'bg-[#E31837] text-white'
                      : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                  }`}
                >
                  {c.name.split(' ')[0]}
                </button>
              ))}
            </div>
          </div>

          <div className="p-4 border-b border-slate-800/80 bg-slate-900/40 grid grid-cols-2 sm:grid-cols-4 gap-3">
            {numericClusterFields.slice(0, 8).map(([key, val]) => (
              <div key={key}>
                <label className="block text-[10px] font-mono uppercase text-slate-400 mb-1 truncate" title={key}>
                  {prettyLabel(key)}
                </label>
                <input
                  type="number"
                  step="any"
                  value={val}
                  onChange={(e) => updateClusterField(key, e.target.value)}
                  className="w-full font-mono text-xs bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white focus:outline-none focus:border-sky-400"
                />
              </div>
            ))}
          </div>

          <div className="p-4 grid grid-cols-1 md:grid-cols-2 gap-2.5 max-h-[410px] overflow-y-auto">
            {Object.entries(cluster?.rates || {}).map(([code, r]) => (
              <div
                key={code}
                className="flex items-center justify-between gap-2 p-2.5 rounded-xl bg-slate-900/70 border border-slate-800/80"
              >
                <div className="min-w-0">
                  <div className="text-xs font-medium text-slate-200 truncate" title={r.name}>
                    {r.name}
                  </div>
                  <div className="font-mono text-[10px] text-slate-500">
                    {code} • {r.category || 'Rate'}
                  </div>
                </div>
                <div className="flex items-center gap-1 shrink-0">
                  <span className="text-[11px] font-mono text-slate-400">₹</span>
                  <input
                    type="number"
                    step="any"
                    value={r.rate_inr}
                    onChange={(e) => updateRate(code, e.target.value)}
                    className="w-24 font-mono text-xs text-right bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-amber-300 focus:outline-none focus:border-amber-400"
                  />
                  <span className="text-[10px] font-mono text-slate-500">/{r.unit}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
