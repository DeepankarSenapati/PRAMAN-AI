import React, { useEffect, useState, useCallback } from 'react';
import {
  Activity,
  Bot,
  CheckCircle2,
  Cpu,
  Database,
  Download,
  FileUp,
  Layers,
  Loader2,
  Play,
  ShieldCheck,
  Sparkles,
  TrendingDown,
  Upload,
  Zap,
} from 'lucide-react';
import {
  fetchDna,
  fetchHealth,
  fetchParts,
  formatInr,
  recalculateZbc,
  resetDna,
  saveDna,
  streamAnalyzeSample,
  streamAnalyzeUpload,
} from './api.js';
import BlueprintInspector from './components/BlueprintInspector.jsx';
import CostWaterfallAndSimulator from './components/CostWaterfallAndSimulator.jsx';
import QuoteForensicsPanel from './components/QuoteForensicsPanel.jsx';
import CompanyDnaVault from './components/CompanyDnaVault.jsx';
import CopilotView from './components/CopilotView.jsx';
import PortfolioView from './components/PortfolioView.jsx';

const INITIAL_PIPELINE = [
  { step: 1, name: 'Drawing & GD&T Vision', status: 'idle', elapsed_s: null, tokens: null },
  { step: 2, name: 'Process Routing & ZBC', status: 'idle', elapsed_s: null, tokens: null },
  { step: 3, name: 'Quote Forensics & VAVE', status: 'idle', elapsed_s: null, tokens: null },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('workbench');
  const [health, setHealth] = useState(null);
  const [dna, setDna] = useState(null);
  const [parts, setParts] = useState([]);
  const [selectedPartId, setSelectedPartId] = useState(null);
  const [clusterId, setClusterId] = useState('chakan_pune');

  const [blueprintUrl, setBlueprintUrl] = useState(null);
  const [customMode, setCustomMode] = useState(false);
  const [customFile, setCustomFile] = useState(null);
  const [customQuoteInr, setCustomQuoteInr] = useState('');
  const [customVolume, setCustomVolume] = useState(60000);
  const [customNotes, setCustomNotes] = useState('');

  const [pipeline, setPipeline] = useState(INITIAL_PIPELINE);
  const [pipelineMsg, setPipelineMsg] = useState('Select a Mahindra engineering drawing and launch Aven-M (Gemini 4 Hydrogen).');
  const [isRunning, setIsRunning] = useState(false);
  const [runStats, setRunStats] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);

  const [extraction, setExtraction] = useState(null);
  const [shouldCost, setShouldCost] = useState(null);
  const [quoteAnalysis, setQuoteAnalysis] = useState(null);
  const [factPack, setFactPack] = useState(null);

  const [simParams, setSimParams] = useState(null);
  const [baseSimParams, setBaseSimParams] = useState(null);
  const [activeQuotes, setActiveQuotes] = useState([]);
  const [isRecalculating, setIsRecalculating] = useState(false);

  const selectedPart = parts.find((p) => p.id === selectedPartId) || null;

  useEffect(() => {
    Promise.all([fetchHealth(), fetchDna(), fetchParts()])
      .then(([h, d, pRes]) => {
        setHealth(h);
        setDna(d);
        setParts(pRes.parts || []);
        if (pRes.parts?.length > 0) {
          loadPartPreview(pRes.parts[0], d);
        }
      })
      .catch((err) => setErrorMsg(err.message));
  }, []);

  const loadPartPreview = useCallback(async (part) => {
    setCustomMode(false);
    setSelectedPartId(part.id);
    setClusterId(part.cluster_id);
    setBlueprintUrl(part.blueprint_url);
    setExtraction(null);
    setFactPack(null);
    setPipeline(INITIAL_PIPELINE);
    setRunStats(null);
    setErrorMsg(null);
    setPipelineMsg(`Loaded ${part.part_number}. Instant deterministic baseline ready — click "Run Aven-M" for live Gemini 4 Hydrogen Vision + Negotiation Fact Pack.`);

    const seed = part.baseline_seed;
    const initParams = {
      cluster_id: part.cluster_id,
      material_code: part.material_code,
      net_weight_kg: seed.net_weight_kg,
      scrap_pct: seed.scrap_pct,
      operations: seed.operations,
      bought_out_components: seed.bought_out_components || [],
      tooling_cost_inr: seed.tooling_cost_inr,
      annual_volume: part.annual_volume,
      program_years: part.program_years,
      batch_size: part.batch_size,
      rejection_pct: seed.rejection_pct,
      material_rate_override: null,
      margin_pct_override: null,
      oee_pct_override: null,
    };
    setSimParams(initParams);
    setBaseSimParams(structuredClone(initParams));
    setActiveQuotes(part.supplier_quotes || []);

    try {
      const res = await recalculateZbc({ ...initParams, supplier_quotes: part.supplier_quotes || [] });
      setShouldCost(res.should_cost);
      setQuoteAnalysis(res.quote_analysis);
    } catch (e) {
      setErrorMsg(e.message);
    }
  }, []);

  const triggerRecalc = async (nextParams, quotesList) => {
    setIsRecalculating(true);
    try {
      const res = await recalculateZbc({ ...nextParams, supplier_quotes: quotesList });
      setShouldCost(res.should_cost);
      setQuoteAnalysis(res.quote_analysis);
    } catch (e) {
      console.error(e);
    } finally {
      setIsRecalculating(false);
    }
  };

  const handleClusterSwitch = (newCluster) => {
    setClusterId(newCluster);
    if (simParams) {
      const updated = { ...simParams, cluster_id: newCluster };
      setSimParams(updated);
      triggerRecalc(updated, activeQuotes);
    }
  };

  const handleSimChange = (field, value) => {
    if (!simParams) return;
    const updated = { ...simParams, [field]: value };
    setSimParams(updated);
    triggerRecalc(updated, activeQuotes);
  };

  const handleOpChange = (opIdx, field, value) => {
    if (!simParams) return;
    const nextOps = simParams.operations.map((op, i) =>
      i === opIdx ? { ...op, [field]: value } : op
    );
    const updated = { ...simParams, operations: nextOps };
    setSimParams(updated);
    triggerRecalc(updated, activeQuotes);
  };

  const handleResetSim = () => {
    if (!baseSimParams) return;
    const clone = structuredClone(baseSimParams);
    setSimParams(clone);
    setClusterId(clone.cluster_id);
    triggerRecalc(clone, activeQuotes);
  };

  const handleAvenEvent = (eventType, data) => {
    if (eventType === 'agent_status') {
      setPipelineMsg(data.detail || `Running ${data.agent}...`);
      setPipeline((prev) =>
        prev.map((p) => (p.step === data.step ? { ...p, status: 'running' } : p))
      );
    } else if (eventType === 'agent_result') {
      setPipeline((prev) =>
        prev.map((p) =>
          p.step === data.step
            ? { ...p, status: 'done', elapsed_s: data.elapsed_s, tokens: data.tokens }
            : p
        )
      );
      if (data.step === 1) {
        setExtraction(data.data);
      } else if (data.step === 2) {
        const sc = data.data.should_cost;
        const qa = data.data.quote_analysis;
        const routing = data.data.routing;
        setShouldCost(sc);
        setQuoteAnalysis(qa);
        const liveSim = {
          cluster_id: sc.cluster_id,
          material_code: sc.material_code,
          net_weight_kg: sc.assumptions.net_weight_kg,
          scrap_pct: sc.assumptions.scrap_pct,
          operations: routing.operations,
          bought_out_components: routing.bought_out_components || [],
          tooling_cost_inr: sc.assumptions.tooling_cost_inr,
          annual_volume: sc.assumptions.annual_volume,
          program_years: sc.assumptions.program_years,
          batch_size: sc.assumptions.batch_size,
          rejection_pct: sc.assumptions.rejection_pct,
          material_rate_override: null,
          margin_pct_override: null,
          oee_pct_override: null,
        };
        setSimParams(liveSim);
        setBaseSimParams(structuredClone(liveSim));
        if (qa?.quotes) setActiveQuotes(qa.quotes);
      } else if (data.step === 3) {
        setFactPack(data.data);
      }
    } else if (eventType === 'complete') {
      setRunStats(data);
      setPipelineMsg(
        `Aven-M completed in ${data.total_elapsed_s}s using ${data.model} (${(data.total_tokens || 0).toLocaleString()} tokens).`
      );
    } else if (eventType === 'error') {
      setErrorMsg(`Aven-M Agent Error (${data.type}): ${data.message}`);
      setPipeline((prev) => prev.map((p) => (p.status === 'running' ? { ...p, status: 'error' } : p)));
    }
  };

  const handleRunSample = async () => {
    if (!selectedPartId || isRunning) return;
    setIsRunning(true);
    setErrorMsg(null);
    setRunStats(null);
    setExtraction(null);
    setFactPack(null);
    setPipeline(INITIAL_PIPELINE);
    try {
      await streamAnalyzeSample(selectedPartId, clusterId, handleAvenEvent);
    } catch (e) {
      setErrorMsg(e.message);
    } finally {
      setIsRunning(false);
    }
  };

  const handleCustomFileChange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setCustomFile(file);
    setCustomMode(true);
    setSelectedPartId(null);
    setExtraction(null);
    setFactPack(null);
    setPipeline(INITIAL_PIPELINE);
    if (file.type.startsWith('image/')) {
      setBlueprintUrl(URL.createObjectURL(file));
    } else {
      setBlueprintUrl(null);
    }
  };

  const handleRunCustomUpload = async () => {
    if (!customFile || isRunning) return;
    setIsRunning(true);
    setErrorMsg(null);
    setRunStats(null);
    setExtraction(null);
    setFactPack(null);
    setPipeline(INITIAL_PIPELINE);
    try {
      const fd = new FormData();
      fd.append('file', customFile);
      fd.append('cluster_id', clusterId);
      fd.append('annual_volume', String(customVolume || 60000));
      fd.append('program_years', '5');
      if (customQuoteInr) fd.append('supplier_quote_inr', String(customQuoteInr));
      if (customNotes) fd.append('notes', customNotes);
      await streamAnalyzeUpload(fd, handleAvenEvent);
    } catch (e) {
      setErrorMsg(e.message);
    } finally {
      setIsRunning(false);
    }
  };

  const exportFactPackDossier = () => {
    const payload = {
      exported_at: new Date().toISOString(),
      system: 'Mahindra PRAMAN-AI (Sovereign Local ZBC)',
      model: 'gemini-4-hydrogen',
      part: selectedPart || { part_name: extraction?.part_name || customFile?.name },
      vision_extraction: extraction,
      deterministic_should_cost: shouldCost,
      supplier_quote_forensics: quoteAnalysis,
      negotiation_fact_pack: factPack,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `PRAMAN-FactPack-${(selectedPart?.part_number || 'CUSTOM').replace(/\s+/g, '_')}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleSaveDna = async (updatedDna) => {
    const res = await saveDna(updatedDna);
    setDna(res.dna);
    if (simParams) {
      triggerRecalc(simParams, activeQuotes);
    }
    const pRes = await fetchParts();
    setParts(pRes.parts || []);
  };

  const handleResetDna = async () => {
    const res = await resetDna();
    setDna(res.dna);
    if (simParams) {
      triggerRecalc(simParams, activeQuotes);
    }
    const pRes = await fetchParts();
    setParts(pRes.parts || []);
    return res.dna;
  };

  return (
    <div className="min-h-screen bg-[#090D16] text-slate-100 blueprint-grid flex flex-col">
      <header className="sticky top-0 z-30 bg-[#0B1120]/95 backdrop-blur-md border-b border-slate-800/90 px-4 lg:px-6 py-3">
        <div className="max-w-[1680px] mx-auto flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[#E31837] to-[#991025] flex items-center justify-center shadow-lg shadow-[#E31837]/30 font-extrabold text-white text-sm tracking-tight">
              M
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-sm sm:text-base font-extrabold tracking-tight text-white">
                  MAHINDRA <span className="text-[#E31837]">PRAMAN-AI</span>
                </h1>
                <span className="hidden sm:inline-block text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                  SOVEREIGN ZBC &amp; RFQ OS
                </span>
              </div>
              <div className="flex items-center gap-3 text-[11px] text-slate-400">
                <span className="inline-flex items-center gap-1.5 text-emerald-400 font-mono">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                  {health?.model || 'gemini-4-hydrogen'}
                </span>
                <span className="hidden md:inline-flex items-center gap-1 text-sky-300 font-mono">
                  <ShieldCheck className="w-3 h-3" /> 100% Local Runtime • Zero Cloud Storage
                </span>
              </div>
            </div>
          </div>

          <nav className="flex items-center gap-1 bg-slate-900/90 border border-slate-800 p-1 rounded-xl">
            {[
              { id: 'workbench', label: 'Aven-M Workbench', icon: Cpu },
              { id: 'dna', label: 'Company DNA Vault', icon: Database },
              { id: 'copilot', label: 'Negotiation Copilot', icon: Bot },
              { id: 'portfolio', label: 'Portfolio Command', icon: Layers },
            ].map((tab) => {
              const Icon = tab.icon;
              const active = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer ${
                    active
                      ? 'bg-[#E31837] text-white shadow-md shadow-[#E31837]/25'
                      : 'text-slate-400 hover:text-white hover:bg-slate-800/70'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </nav>

          {dna && (
            <div className="flex items-center gap-2">
              <span className="hidden xl:inline text-[10px] font-mono uppercase text-slate-400">Plant Cluster:</span>
              <select
                value={clusterId}
                onChange={(e) => handleClusterSwitch(e.target.value)}
                className="bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-xs font-medium text-sky-300 focus:outline-none focus:border-sky-400 cursor-pointer"
              >
                {Object.values(dna.clusters).map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>
      </header>

      <main className="flex-1 max-w-[1680px] w-full mx-auto px-4 lg:px-6 py-4">
        {errorMsg && (
          <div className="mb-4 p-3 rounded-xl bg-rose-950/60 border border-rose-500/40 text-rose-200 text-xs flex items-center justify-between">
            <span>{errorMsg}</span>
            <button onClick={() => setErrorMsg(null)} className="text-rose-300 hover:text-white font-mono text-xs cursor-pointer">
              DISMISS
            </button>
          </div>
        )}

        {activeTab === 'dna' && (
          <CompanyDnaVault dna={dna} onSave={handleSaveDna} onReset={handleResetDna} />
        )}

        {activeTab === 'copilot' && (
          <CopilotView
            partName={selectedPart?.part_name || extraction?.part_name || 'Active RFQ'}
            contextSnapshot={{
              part: selectedPart,
              extraction,
              should_cost: shouldCost,
              quote_analysis: quoteAnalysis,
              fact_pack: factPack,
              active_cluster: dna?.clusters?.[clusterId]?.name,
            }}
          />
        )}

        {activeTab === 'portfolio' && (
          <PortfolioView
            parts={parts}
            onSelectPart={(id) => {
              const p = parts.find((x) => x.id === id);
              if (p) {
                loadPartPreview(p, dna);
                setActiveTab('workbench');
              }
            }}
          />
        )}

        {activeTab === 'workbench' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
            <aside className="lg:col-span-3 space-y-4">
              <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
                <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-200">
                    Mahindra RFQ Packages
                  </span>
                  <span className="font-mono text-[10px] text-sky-400">{parts.length} BENCHMARKS</span>
                </div>
                <div className="divide-y divide-slate-800/70">
                  {parts.map((p) => {
                    const isSelected = !customMode && selectedPartId === p.id;
                    const isEvBeyond = p.id === 'inglo-800v-inverter-busbar';
                    return (
                      <button
                        key={p.id}
                        onClick={() => loadPartPreview(p, dna)}
                        className={`w-full text-left p-3.5 transition cursor-pointer ${
                          isSelected
                            ? 'bg-[#E31837]/12 border-l-3 border-l-[#E31837]'
                            : 'hover:bg-slate-800/40'
                        }`}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <span className="text-xs font-semibold text-white leading-snug">
                            {p.part_name}
                          </span>
                          {isEvBeyond && (
                            <span className="shrink-0 text-[9px] font-mono font-bold px-1.5 py-0.5 rounded bg-violet-500/20 text-violet-300 border border-violet-500/35">
                              BEYOND LEVELPLANE
                            </span>
                          )}
                        </div>
                        <div className="font-mono text-[10px] text-slate-400 mt-1">
                          {p.part_number} • {p.commodity}
                        </div>
                        <div className="flex items-center justify-between mt-2 text-[11px] font-mono">
                          <span className="text-slate-300">
                            ZBC: <strong className="text-sky-300">₹{Math.round(p.preview_should_cost_inr)}</strong>
                          </span>
                          <span className="text-emerald-400 font-semibold">
                            Save ₹{p.preview_savings_cr} Cr/yr
                          </span>
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="bg-[#0E1525] border border-dashed border-sky-500/40 rounded-2xl p-4 space-y-3">
                <div className="flex items-center gap-2 text-xs font-semibold text-sky-300">
                  <FileUp className="w-4 h-4" />
                  Analyze Your Own Drawing / PDF
                </div>
                <p className="text-[11px] text-slate-400 leading-relaxed">
                  Drop any 2D engineering drawing (PNG/JPG/PDF). Gemini 4 Hydrogen extracts geometry, routes operations, and builds a ZBC sheet locally.
                </p>

                <label className="flex flex-col items-center justify-center p-3 rounded-xl bg-slate-900/80 border border-slate-700/80 hover:border-sky-400 transition cursor-pointer">
                  <Upload className="w-5 h-5 text-sky-400 mb-1" />
                  <span className="text-xs font-medium text-slate-200 truncate max-w-full">
                    {customFile ? customFile.name : 'Choose Drawing PNG / JPG / PDF'}
                  </span>
                  <input
                    type="file"
                    accept="image/png,image/jpeg,image/webp,application/pdf"
                    onChange={handleCustomFileChange}
                    className="hidden"
                  />
                </label>

                {customFile && (
                  <div className="space-y-2 pt-1">
                    <div className="grid grid-cols-2 gap-2">
                      <div>
                        <label className="block text-[10px] font-mono text-slate-400 mb-0.5">Annual Vol</label>
                        <input
                          type="number"
                          value={customVolume}
                          onChange={(e) => setCustomVolume(Number(e.target.value))}
                          className="w-full font-mono text-xs bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-white"
                        />
                      </div>
                      <div>
                        <label className="block text-[10px] font-mono text-slate-400 mb-0.5">Vendor Quote (₹)</label>
                        <input
                          type="number"
                          placeholder="Auto +18%"
                          value={customQuoteInr}
                          onChange={(e) => setCustomQuoteInr(e.target.value)}
                          className="w-full font-mono text-xs bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-white"
                        />
                      </div>
                    </div>
                    <input
                      type="text"
                      placeholder="Optional engineering / supplier notes..."
                      value={customNotes}
                      onChange={(e) => setCustomNotes(e.target.value)}
                      className="w-full text-xs bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white"
                    />
                    <button
                      onClick={handleRunCustomUpload}
                      disabled={isRunning}
                      className="w-full inline-flex items-center justify-center gap-2 py-2 rounded-xl bg-sky-500 hover:bg-sky-400 text-slate-950 text-xs font-bold transition cursor-pointer"
                    >
                      {isRunning ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
                      Run Gemini 4 Hydrogen on Upload
                    </button>
                  </div>
                )}
              </div>
            </aside>

            <section className="lg:col-span-9 space-y-4">
              <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <Activity className="w-4 h-4 text-[#E31837]" />
                      <h2 className="text-sm font-bold text-white">
                        {customMode
                          ? customFile?.name || 'Custom Engineering Drawing'
                          : selectedPart?.part_name || 'Select a Part'}
                      </h2>
                      {selectedPart && !customMode && (
                        <span className="font-mono text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                          {selectedPart.vehicle_program}
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-slate-400 mt-1">{pipelineMsg}</p>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={exportFactPackDossier}
                      disabled={!shouldCost}
                      className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 disabled:opacity-40 text-xs font-medium text-slate-200 transition cursor-pointer"
                    >
                      <Download className="w-3.5 h-3.5" /> Export Fact Pack
                    </button>
                    <button
                      onClick={customMode ? handleRunCustomUpload : handleRunSample}
                      disabled={isRunning || (!selectedPartId && !customFile)}
                      className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-[#E31837] to-rose-600 hover:from-[#f01c3d] hover:to-rose-500 disabled:opacity-50 text-xs font-bold text-white shadow-lg shadow-[#E31837]/30 transition cursor-pointer"
                    >
                      {isRunning ? (
                        <>
                          <Loader2 className="w-4 h-4 animate-spin" /> Running Aven-M...
                        </>
                      ) : (
                        <>
                          <Play className="w-3.5 h-3.5 fill-current" /> Run Aven-M (Gemini 4 Hydrogen)
                        </>
                      )}
                    </button>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
                  {pipeline.map((node) => {
                    const isActive = node.status === 'running';
                    const isDone = node.status === 'done';
                    return (
                      <div
                        key={node.step}
                        className={`rounded-xl px-3 py-2.5 border flex items-center justify-between transition ${
                          isActive
                            ? 'bg-sky-500/12 border-sky-400/60 shadow-[0_0_16px_rgba(56,189,248,0.15)]'
                            : isDone
                            ? 'bg-emerald-500/10 border-emerald-500/35'
                            : 'bg-slate-900/60 border-slate-800/80'
                        }`}
                      >
                        <div className="flex items-center gap-2.5 min-w-0">
                          <div
                            className={`w-6 h-6 rounded-lg flex items-center justify-center font-mono text-[11px] font-bold shrink-0 ${
                              isActive
                                ? 'bg-sky-500 text-slate-950'
                                : isDone
                                ? 'bg-emerald-500 text-slate-950'
                                : 'bg-slate-800 text-slate-400'
                            }`}
                          >
                            {isActive ? (
                              <Loader2 className="w-3.5 h-3.5 animate-spin" />
                            ) : isDone ? (
                              <CheckCircle2 className="w-3.5 h-3.5" />
                            ) : (
                              node.step
                            )}
                          </div>
                          <div className="min-w-0">
                            <div className="text-xs font-semibold text-slate-100 truncate">{node.name}</div>
                            <div className="font-mono text-[10px] text-slate-400">
                              {isActive
                                ? 'Gemini 4 Hydrogen active...'
                                : isDone
                                ? `${node.elapsed_s}s • ${(node.tokens || 0).toLocaleString()} tok`
                                : 'Standby'}
                            </div>
                          </div>
                        </div>
                        {isDone && <Zap className="w-3.5 h-3.5 text-emerald-400 shrink-0" />}
                      </div>
                    );
                  })}
                </div>
              </div>

              {shouldCost && (
                <div className="grid grid-cols-2 xl:grid-cols-4 gap-3">
                  <div className="bg-[#0E1525] border border-sky-500/30 rounded-2xl p-3.5">
                    <div className="text-[10px] font-mono uppercase text-sky-400">Mahindra ZBC Should-Cost</div>
                    <div className="font-mono text-2xl font-extrabold text-white mt-1">
                      {formatInr(shouldCost.cost_buckets.should_cost_total_inr)}
                    </div>
                    <div className="text-[11px] text-slate-400 font-mono mt-0.5">
                      ±4% Target Band • {shouldCost.cluster_name.split(' ')[0]}
                    </div>
                  </div>

                  <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-3.5">
                    <div className="text-[10px] font-mono uppercase text-slate-400">L1 Supplier Quote</div>
                    <div className="font-mono text-2xl font-extrabold text-white mt-1">
                      {quoteAnalysis ? formatInr(quoteAnalysis.l1_quoted_inr) : '—'}
                    </div>
                    <div
                      className={`text-[11px] font-mono mt-0.5 ${
                        (quoteAnalysis?.l1_variance_pct || 0) > 5 ? 'text-amber-400' : 'text-emerald-400'
                      }`}
                    >
                      {quoteAnalysis
                        ? `${quoteAnalysis.l1_variance_pct >= 0 ? '+' : ''}${quoteAnalysis.l1_variance_pct}% vs. ZBC (${quoteAnalysis.l1_supplier?.split(' ')[0]})`
                        : 'Awaiting quotes'}
                    </div>
                  </div>

                  <div className="bg-gradient-to-br from-emerald-950/60 to-[#0E1525] border border-emerald-500/35 rounded-2xl p-3.5">
                    <div className="text-[10px] font-mono uppercase text-emerald-300 flex items-center gap-1">
                      <TrendingDown className="w-3 h-3" /> Annualized Savings (Avg)
                    </div>
                    <div className="font-mono text-2xl font-extrabold text-emerald-300 mt-1">
                      ₹{quoteAnalysis ? quoteAnalysis.avg_annual_savings_cr.toFixed(2) : '0.00'} Cr
                    </div>
                    <div className="text-[11px] text-emerald-200/80 font-mono mt-0.5">
                      L1 Savings: ₹{quoteAnalysis ? quoteAnalysis.l1_annual_savings_cr.toFixed(2) : '0.00'} Cr/yr
                    </div>
                  </div>

                  <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-3.5">
                    <div className="text-[10px] font-mono uppercase text-slate-400">5-Yr Program Impact</div>
                    <div className="font-mono text-2xl font-extrabold text-white mt-1">
                      ₹{quoteAnalysis ? (quoteAnalysis.avg_annual_savings_cr * (shouldCost.assumptions.program_years || 5)).toFixed(2) : '0.00'} Cr
                    </div>
                    <div className="text-[11px] text-slate-400 font-mono mt-0.5">
                      {shouldCost.assumptions.lifetime_volume.toLocaleString('en-IN')} lifetime pcs
                    </div>
                  </div>
                </div>
              )}

              <BlueprintInspector
                blueprintUrl={blueprintUrl}
                partMeta={selectedPart || (extraction ? { part_number: extraction.part_number, part_name: extraction.part_name } : null)}
                extraction={extraction}
                isScanning={pipeline[0].status === 'running'}
              />

              {shouldCost && simParams && (
                <CostWaterfallAndSimulator
                  shouldCost={shouldCost}
                  quoteAnalysis={quoteAnalysis}
                  simParams={simParams}
                  onSimChange={handleSimChange}
                  onOpChange={handleOpChange}
                  onResetSim={handleResetSim}
                  dna={dna}
                  clusterId={clusterId}
                  isRecalculating={isRecalculating}
                />
              )}

              {quoteAnalysis && (
                <QuoteForensicsPanel
                  quoteAnalysis={quoteAnalysis}
                  factPack={factPack}
                  annualVolume={shouldCost?.assumptions?.annual_volume}
                />
              )}
            </section>
          </div>
        )}
      </main>
    </div>
  );
}
