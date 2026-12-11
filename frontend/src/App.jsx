import React, { useEffect, useState, useCallback } from 'react';
import {
  Activity,
  Bot,
  Building2,
  CheckCircle2,
  Cog,
  Cpu,
  Database,
  Download,
  FileUp,
  Layers,
  Loader2,
  Play,
  PlusCircle,
  ShieldCheck,
  Sparkles,
  Sun,
  Terminal,
  TrendingDown,
  Truck,
  Upload,
  Zap,
} from 'lucide-react';
import {
  exportBoqSpreadsheet,
  fetchHealth,
  fetchPackDna,
  fetchPacks,
  fetchPackSamples,
  fetchPortfolioSummary,
  formatUnitValue,
  importBoqSpreadsheet,
  recalculatePack,
  resetPackDna,
  savePackDna,
  streamAnalyzeSample,
  streamAnalyzeUpload,
} from './api.js';
import BlueprintInspector from './components/BlueprintInspector.jsx';
import CostWaterfallAndSimulator from './components/CostWaterfallAndSimulator.jsx';
import QuoteForensicsPanel from './components/QuoteForensicsPanel.jsx';
import CompanyDnaVault from './components/CompanyDnaVault.jsx';
import CopilotView from './components/CopilotView.jsx';
import PortfolioView from './components/PortfolioView.jsx';
import B2bApiConsole from './components/B2bApiConsole.jsx';

const PACK_ICONS = {
  Building2,
  Sun,
  ShieldCheck,
  Truck,
  Cog,
};

const INITIAL_PIPELINE = [
  { step: 1, name: 'Multimodal Vision Extraction', status: 'idle', elapsed_s: null, tokens: null },
  { step: 2, name: 'Scope Mapping & Deterministic Math', status: 'idle', elapsed_s: null, tokens: null },
  { step: 3, name: 'Variance Forensics & Action Draft', status: 'idle', elapsed_s: null, tokens: null },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('workbench');
  const [health, setHealth] = useState(null);
  const [packs, setPacks] = useState([]);
  const [pluginSdk, setPluginSdk] = useState(null);
  const [crossPortfolio, setCrossPortfolio] = useState(null);

  const [activePackId, setActivePackId] = useState('build');
  const [dna, setDna] = useState(null);
  const [samples, setSamples] = useState([]);
  const [selectedSampleId, setSelectedSampleId] = useState(null);
  const [clusterId, setClusterId] = useState('');

  const [blueprintUrl, setBlueprintUrl] = useState(null);
  const [customMode, setCustomMode] = useState(false);
  const [customFile, setCustomFile] = useState(null);
  const [customQuote, setCustomQuote] = useState('');
  const [customScale, setCustomScale] = useState('');
  const [customNotes, setCustomNotes] = useState('');

  const [pipeline, setPipeline] = useState(INITIAL_PIPELINE);
  const [pipelineMsg, setPipelineMsg] = useState('Initializing PRAMAN-AI sovereign multi-vertical engine...');
  const [isRunning, setIsRunning] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);

  const [extraction, setExtraction] = useState(null);
  const [shouldCost, setShouldCost] = useState(null);
  const [quoteAnalysis, setQuoteAnalysis] = useState(null);
  const [factPack, setFactPack] = useState(null);

  const [simParams, setSimParams] = useState(null);
  const [baseSimParams, setBaseSimParams] = useState(null);
  const [activeQuotes, setActiveQuotes] = useState([]);
  const [isRecalculating, setIsRecalculating] = useState(false);

  const activePack = packs.find((p) => p.id === activePackId) || packs[0] || null;
  const selectedSample = samples.find((s) => s.id === selectedSampleId) || null;

  const loadSamplePreview = useCallback(async (packObj, sample) => {
    setCustomMode(false);
    setSelectedSampleId(sample.id);
    setClusterId(sample.cluster_id);
    setBlueprintUrl(sample.blueprint_url);
    setExtraction(null);
    setFactPack(null);
    setPipeline(INITIAL_PIPELINE);
    setErrorMsg(null);
    setPipelineMsg(
      `Loaded ${sample.doc_code} (${packObj.code}). Deterministic baseline ready — click "Run Aven-M" for live Gemini 4 Hydrogen Vision + Forensics.`
    );

    const initParams = structuredClone(sample.baseline_params || {});
    setSimParams(initParams);
    setBaseSimParams(structuredClone(initParams));
    setActiveQuotes(sample.vendor_quotes || []);

    try {
      const res = await recalculatePack(packObj.id, initParams, sample.vendor_quotes || []);
      setShouldCost(res.should_cost);
      setQuoteAnalysis(res.quote_analysis);
    } catch (e) {
      setErrorMsg(e.message);
    }
  }, []);

  const loadVerticalPack = useCallback(
    async (packId, packsList) => {
      const targetPack = (packsList || packs).find((p) => p.id === packId);
      setActivePackId(packId);
      setErrorMsg(null);
      setCustomFile(null);
      setCustomMode(false);
      try {
        const [dRes, sRes] = await Promise.all([fetchPackDna(packId), fetchPackSamples(packId)]);
        setDna(dRes);
        const list = sRes.samples || [];
        setSamples(list);
        const packMeta = targetPack || sRes.pack;
        if (list.length > 0 && packMeta) {
          await loadSamplePreview(packMeta, list[0]);
        }
      } catch (e) {
        setErrorMsg(e.message);
      }
    },
    [packs, loadSamplePreview]
  );

  // Initial bootstrap: Health + Registered Plugins + Cross-Vertical Rollup + Default PRAMAN-BUILD
  useEffect(() => {
    Promise.all([fetchHealth(), fetchPacks(), fetchPortfolioSummary()])
      .then(async ([h, pRes, portRes]) => {
        setHealth(h);
        const loadedPacks = pRes.packs || [];
        setPacks(loadedPacks);
        setPluginSdk(pRes.plugin_sdk || null);
        setCrossPortfolio(portRes);
        const defaultId = loadedPacks.some((p) => p.id === 'build')
          ? 'build'
          : loadedPacks[0]?.id;
        if (defaultId) {
          await loadVerticalPack(defaultId, loadedPacks);
        }
      })
      .catch((err) => setErrorMsg(err.message));
  }, []);

  const triggerRecalc = async (packId, nextParams, quotesList) => {
    setIsRecalculating(true);
    try {
      const res = await recalculatePack(packId, nextParams, quotesList);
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
    if (simParams && activePack) {
      const updated = { ...simParams, cluster_id: newCluster };
      setSimParams(updated);
      triggerRecalc(activePack.id, updated, activeQuotes);
    }
  };

  const handleSimChange = (field, value) => {
    if (!simParams || !activePack) return;
    const updated = { ...simParams, [field]: value };
    setSimParams(updated);
    triggerRecalc(activePack.id, updated, activeQuotes);
  };

  const handleLineItemChange = (idx, field, value) => {
    if (!simParams || !activePack) return;
    const listKey = Array.isArray(simParams.operations) ? 'operations' : 'line_items';
    const currentList = simParams[listKey] || [];
    const nextList = currentList.map((item, i) => {
      if (i !== idx) return item;
      if (listKey === 'operations') {
        if (field === 'rate_code') return { ...item, machine_code: value };
        if (field === 'qty') return { ...item, cycle_time_sec: value };
        if (field === 'factor') return { ...item, cavities: Math.max(1, Math.round(value)) };
      }
      return { ...item, [field]: value };
    });
    const updated = { ...simParams, [listKey]: nextList };
    setSimParams(updated);
    triggerRecalc(activePack.id, updated, activeQuotes);
  };

  const handleResetSim = () => {
    if (!baseSimParams || !activePack) return;
    const clone = structuredClone(baseSimParams);
    setSimParams(clone);
    setClusterId(clone.cluster_id || activePack.default_cluster_id);
    triggerRecalc(activePack.id, clone, activeQuotes);
  };

  const handleExportBoq = async (format) => {
    if (!activePack || !simParams) return;
    try {
      await exportBoqSpreadsheet(
        activePack.id,
        selectedSample?.title || extraction?.document_title || `${activePack.code} Audit`,
        simParams,
        activeQuotes,
        format
      );
    } catch (err) {
      setErrorMsg(err.message);
    }
  };

  const handleImportBoq = async (file) => {
    if (!activePack || !simParams) return 0;
    const res = await importBoqSpreadsheet(activePack.id, clusterId || activePack.default_cluster_id, file);
    const listKey = Array.isArray(simParams.operations) ? 'operations' : 'line_items';
    let nextItems = res.line_items;
    if (listKey === 'operations') {
      nextItems = res.line_items.map((li) => ({
        op_no: li.code,
        name: li.name,
        machine_code: li.rate_code,
        cycle_time_sec: li.qty,
        cavities: Math.max(1, Math.round(li.factor || 1)),
        operators: 1.0,
        setup_time_min: 30,
        rationale: li.rationale,
      }));
    }
    const updated = { ...simParams, [listKey]: nextItems };
    setSimParams(updated);
    await triggerRecalc(activePack.id, updated, activeQuotes);
    return res.count;
  };

  const handleAvenEvent = (eventType, data) => {
    if (eventType === 'agent_status') {
      setPipelineMsg(data.detail || `Running ${data.agent}...`);
      setPipeline((prev) =>
        prev.map((p) => (p.step === data.step ? { ...p, status: 'running', name: data.agent || p.name } : p))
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
        const cp = data.data.calc_params;
        setShouldCost(sc);
        setQuoteAnalysis(qa);
        if (cp) {
          setSimParams(cp);
          setBaseSimParams(structuredClone(cp));
        }
        if (qa?.quotes) setActiveQuotes(qa.quotes);
      } else if (data.step === 3) {
        setFactPack(data.data);
      }
    } else if (eventType === 'complete') {
      setPipelineMsg(
        `Aven-M (${data.pack_code}) completed in ${data.total_elapsed_s}s using ${data.model} (${(data.total_tokens || 0).toLocaleString()} tokens).`
      );
    } else if (eventType === 'error') {
      setErrorMsg(`Aven-M Agent Error (${data.type}): ${data.message}`);
      setPipeline((prev) => prev.map((p) => (p.status === 'running' ? { ...p, status: 'error' } : p)));
    }
  };

  const handleRunSample = async () => {
    if (!activePack || !selectedSampleId || isRunning) return;
    setIsRunning(true);
    setErrorMsg(null);
    setExtraction(null);
    setFactPack(null);
    setPipeline(INITIAL_PIPELINE);
    try {
      await streamAnalyzeSample(activePack.id, selectedSampleId, clusterId, handleAvenEvent);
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
    setSelectedSampleId(null);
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
    if (!activePack || !customFile || isRunning) return;
    setIsRunning(true);
    setErrorMsg(null);
    setExtraction(null);
    setFactPack(null);
    setPipeline(INITIAL_PIPELINE);
    try {
      const fd = new FormData();
      fd.append('file', customFile);
      fd.append('cluster_id', clusterId || activePack.default_cluster_id);
      if (customScale) fd.append('scale_value', String(customScale));
      if (customQuote) fd.append('vendor_quote', String(customQuote));
      if (customNotes) fd.append('notes', customNotes);
      await streamAnalyzeUpload(activePack.id, fd, handleAvenEvent);
    } catch (e) {
      setErrorMsg(e.message);
    } finally {
      setIsRunning(false);
    }
  };

  const exportFactPackDossier = () => {
    const payload = {
      exported_at: new Date().toISOString(),
      system: `PRAMAN-AI v2.0 (${activePack?.code})`,
      model: 'gemini-4-hydrogen',
      package: selectedSample || { title: extraction?.document_title || customFile?.name },
      vision_extraction: extraction,
      deterministic_should_cost: shouldCost,
      vendor_variance_forensics: quoteAnalysis,
      executive_fact_pack: factPack,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${activePack?.code || 'PRAMAN'}-Dossier-${(selectedSample?.doc_code || 'CUSTOM').replace(/\s+/g, '_')}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const refreshAfterDnaChange = async (nextDna) => {
    setDna(nextDna);
    if (simParams && activePack) {
      await triggerRecalc(activePack.id, simParams, activeQuotes);
    }
    if (activePack) {
      const [sRes, portRes] = await Promise.all([
        fetchPackSamples(activePack.id),
        fetchPortfolioSummary(),
      ]);
      setSamples(sRes.samples || []);
      setCrossPortfolio(portRes);
    }
  };

  const handleSaveDna = async (updatedDna) => {
    if (!activePack) return;
    const res = await savePackDna(activePack.id, updatedDna);
    await refreshAfterDnaChange(res.dna);
  };

  const handleResetDna = async () => {
    if (!activePack) return null;
    const res = await resetPackDna(activePack.id);
    await refreshAfterDnaChange(res.dna);
    return res.dna;
  };

  const unitSym = shouldCost?.unit_symbol || activePack?.primary_unit_label || '₹';
  const unitDec = shouldCost?.unit_decimals ?? 2;

  return (
    <div className="min-h-screen bg-[#090D16] text-slate-100 blueprint-grid flex flex-col">
      {/* Sticky Command Header + Live 5-Vertical Plugin Switcher */}
      <header className="sticky top-0 z-30 bg-[#0B1120]/95 backdrop-blur-md border-b border-slate-800/90">
        {/* Top Row: Brand, Navigation Tabs, Cluster Switcher */}
        <div className="max-w-[1680px] mx-auto px-4 lg:px-6 py-2.5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[#E31837] to-[#991025] flex items-center justify-center shadow-lg shadow-[#E31837]/30 font-extrabold text-white text-sm tracking-tight">
              P
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-sm sm:text-base font-extrabold tracking-tight text-white">
                  PRAMAN-<span className="text-[#E31837]">AI</span>
                </h1>
                <span className="hidden sm:inline-block text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                  SOVEREIGN MULTI-VERTICAL OS v2.0
                </span>
              </div>
              <div className="flex items-center gap-3 text-[11px] text-slate-400">
                <span className="inline-flex items-center gap-1.5 text-emerald-400 font-mono">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                  {health?.model || 'gemini-4-hydrogen'}
                </span>
                <span className="hidden md:inline-flex items-center gap-1 text-sky-300 font-mono">
                  <ShieldCheck className="w-3 h-3" /> 100% Local Sovereign • {packs.length} Active Plugins
                </span>
              </div>
            </div>
          </div>

          <nav className="flex flex-wrap items-center gap-1 bg-slate-900/90 border border-slate-800 p-1 rounded-xl">
            {[
              { id: 'workbench', label: 'Aven-M Workbench', icon: Cpu },
              { id: 'dna', label: 'DNA Vault', icon: Database },
              { id: 'copilot', label: 'Copilot', icon: Bot },
              { id: 'portfolio', label: 'Portfolio Command', icon: Layers },
              { id: 'api', label: 'B2B API & SDK', icon: Terminal },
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

          {dna && activePack && (
            <div className="flex items-center gap-2">
              <span className="hidden xl:inline text-[10px] font-mono uppercase text-slate-400">
                {activePack.cluster_label}:
              </span>
              <select
                value={clusterId}
                onChange={(e) => handleClusterSwitch(e.target.value)}
                className="bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-xs font-medium text-sky-300 focus:outline-none focus:border-sky-400 cursor-pointer max-w-[230px]"
              >
                {Object.values(dna.clusters || {}).map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>

        {/* Bottom Row: Live Vertical Domain Pack Switcher Strip */}
        <div className="border-t border-slate-800/80 bg-[#080C15]/90">
          <div className="max-w-[1680px] mx-auto px-4 lg:px-6 py-2 flex items-center gap-2 overflow-x-auto">
            <span className="text-[10px] font-mono uppercase tracking-wider text-slate-500 shrink-0 pr-1">
              VERTICAL PLUGINS:
            </span>
            {packs.map((p) => {
              const Icon = PACK_ICONS[p.icon] || Cpu;
              const isSelected = p.id === activePackId;
              return (
                <button
                  key={p.id}
                  onClick={() => loadVerticalPack(p.id, packs)}
                  className={`shrink-0 inline-flex items-center gap-2 px-3 py-1.5 rounded-xl border text-xs transition cursor-pointer ${
                    isSelected
                      ? 'bg-slate-800/95 border-slate-600 text-white shadow-md'
                      : 'bg-slate-900/50 border-slate-800/80 text-slate-400 hover:text-slate-200 hover:border-slate-700'
                  }`}
                  style={
                    isSelected
                      ? { borderColor: p.accent_color, boxShadow: `0 0 14px ${p.accent_color}28` }
                      : undefined
                  }
                >
                  <Icon
                    className="w-3.5 h-3.5 shrink-0"
                    style={{ color: isSelected ? p.accent_color : '#94A3B8' }}
                  />
                  <span className="font-mono font-bold tracking-tight">{p.code}</span>
                  <span className="hidden md:inline text-[11px] text-slate-400 font-normal">
                    {p.mahindra_entity.split('(')[0].trim()}
                  </span>
                </button>
              );
            })}

            <button
              onClick={() => setActiveTab('api')}
              className="shrink-0 ml-auto inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-xl border border-dashed border-slate-700 hover:border-sky-400/60 text-[11px] font-mono text-slate-400 hover:text-sky-300 transition cursor-pointer"
              title="View PRAMAN-XYZ Plugin SDK & B2B API Console"
            >
              <PlusCircle className="w-3.5 h-3.5" /> + PRAMAN-XYZ SDK
            </button>
          </div>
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
          <CompanyDnaVault
            pack={activePack}
            dna={dna}
            onSave={handleSaveDna}
            onReset={handleResetDna}
            onDnaReplaced={refreshAfterDnaChange}
          />
        )}

        {activeTab === 'copilot' && (
          <CopilotView
            pack={activePack}
            itemName={selectedSample?.title || extraction?.document_title || `${activePack?.code} Active Audit`}
            contextSnapshot={{
              pack: activePack?.code,
              package: selectedSample,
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
            pack={activePack}
            samples={samples}
            crossPortfolio={crossPortfolio}
            onSelectSample={(id) => {
              const s = samples.find((x) => x.id === id);
              if (s && activePack) {
                loadSamplePreview(activePack, s);
                setActiveTab('workbench');
              }
            }}
            onSwitchPack={(pid) => loadVerticalPack(pid, packs)}
          />
        )}

        {activeTab === 'api' && (
          <B2bApiConsole packs={packs} activePackId={activePackId} pluginSdk={pluginSdk} />
        )}

        {activeTab === 'workbench' && activePack && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
            {/* Left Sidebar: Vertical Packages + Custom Upload */}
            <aside className="lg:col-span-3 space-y-4">
              <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
                <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-200 truncate">
                    {activePack.entity_labels?.item_plural || 'Packages'}
                  </span>
                  <span
                    className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-slate-800 shrink-0"
                    style={{ color: activePack.accent_color }}
                  >
                    {samples.length} AUDITS
                  </span>
                </div>
                <div className="divide-y divide-slate-800/70">
                  {samples.map((s) => {
                    const isSelected = !customMode && selectedSampleId === s.id;
                    return (
                      <button
                        key={s.id}
                        onClick={() => loadSamplePreview(activePack, s)}
                        className={`w-full text-left p-3.5 transition cursor-pointer ${
                          isSelected
                            ? 'bg-slate-800/60 border-l-3'
                            : 'hover:bg-slate-800/35'
                        }`}
                        style={isSelected ? { borderLeftColor: activePack.accent_color } : undefined}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <span className="text-xs font-semibold text-white leading-snug">{s.title}</span>
                        </div>
                        <div className="font-mono text-[10px] text-slate-400 mt-1 truncate">
                          {s.doc_code} • {s.category}
                        </div>
                        <div className="flex items-center justify-between mt-2 text-[11px] font-mono">
                          <span className="text-slate-300">
                            ZBC:{' '}
                            <strong className="text-sky-300">
                              {formatUnitValue(s.preview_should_cost, s.preview_unit_symbol, s.preview_unit_decimals)}
                            </strong>
                          </span>
                          <span className="text-emerald-400 font-semibold">
                            Save ₹{s.preview_savings_cr}Cr
                          </span>
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Universal Custom Multimodal Document / Photo / CAD Uploader */}
              <div className="bg-[#0E1525] border border-dashed border-sky-500/40 rounded-2xl p-4 space-y-3">
                <div className="flex items-center gap-2 text-xs font-semibold text-sky-300">
                  <FileUp className="w-4 h-4" />
                  Audit Your Own {activePack.short_name} Document / Image
                </div>
                <p className="text-[11px] text-slate-400 leading-relaxed">
                  {activePack.entity_labels?.upload_hint}
                </p>

                <label className="flex flex-col items-center justify-center p-3 rounded-xl bg-slate-900/80 border border-slate-700/80 hover:border-sky-400 transition cursor-pointer">
                  <Upload className="w-5 h-5 text-sky-400 mb-1" />
                  <span className="text-xs font-medium text-slate-200 truncate max-w-full">
                    {customFile ? customFile.name : 'Choose PNG / JPG / WEBP / PDF'}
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
                        <label className="block text-[10px] font-mono text-slate-400 mb-0.5 truncate">
                          {activePack.entity_labels?.scale_input_label || 'Scale'}
                        </label>
                        <input
                          type="number"
                          placeholder="Auto"
                          value={customScale}
                          onChange={(e) => setCustomScale(e.target.value)}
                          className="w-full font-mono text-xs bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-white"
                        />
                      </div>
                      <div>
                        <label className="block text-[10px] font-mono text-slate-400 mb-0.5 truncate">
                          {activePack.entity_labels?.quote_input_label || 'Quote'}
                        </label>
                        <input
                          type="number"
                          placeholder="Auto +18%"
                          value={customQuote}
                          onChange={(e) => setCustomQuote(e.target.value)}
                          className="w-full font-mono text-xs bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-white"
                        />
                      </div>
                    </div>
                    <input
                      type="text"
                      placeholder="Optional scope / vendor notes..."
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

            {/* Right Main Stage */}
            <section className="lg:col-span-9 space-y-4">
              {/* Command Bar + Live 3-Agent Pipeline */}
              <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-4 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <Activity className="w-4 h-4" style={{ color: activePack.accent_color }} />
                      <span
                        className="font-mono text-[10px] font-bold px-2 py-0.5 rounded border"
                        style={{
                          color: activePack.accent_color,
                          borderColor: `${activePack.accent_color}55`,
                          backgroundColor: `${activePack.accent_color}15`,
                        }}
                      >
                        {activePack.code}
                      </span>
                      <h2 className="text-sm font-bold text-white">
                        {customMode
                          ? customFile?.name || 'Custom Document Audit'
                          : selectedSample?.title || 'Select a Package'}
                      </h2>
                      {selectedSample && !customMode && (
                        <span className="font-mono text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                          {selectedSample.program}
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
                      <Download className="w-3.5 h-3.5" /> JSON Dossier
                    </button>
                    <button
                      onClick={customMode ? handleRunCustomUpload : handleRunSample}
                      disabled={isRunning || (!selectedSampleId && !customFile)}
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

              {/* Executive KPI Strip */}
              {shouldCost && (
                <div className="grid grid-cols-2 xl:grid-cols-4 gap-3">
                  <div className="bg-[#0E1525] border border-sky-500/30 rounded-2xl p-3.5">
                    <div className="text-[10px] font-mono uppercase text-sky-400">
                      {activePack.code} Deterministic ZBC
                    </div>
                    <div className="font-mono text-2xl font-extrabold text-white mt-1 truncate">
                      {formatUnitValue(shouldCost.unit_should_cost, unitSym, unitDec)}
                    </div>
                    <div className="text-[11px] text-slate-400 font-mono mt-0.5 truncate">
                      ±4% Target Band • {shouldCost.cluster_name.split(' ')[0]}
                    </div>
                  </div>

                  <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-3.5">
                    <div className="text-[10px] font-mono uppercase text-slate-400">
                      L1 {activePack.entity_labels?.vendor_singular || 'Vendor'} Quote
                    </div>
                    <div className="font-mono text-2xl font-extrabold text-white mt-1 truncate">
                      {quoteAnalysis
                        ? formatUnitValue(quoteAnalysis.l1_quoted_value, unitSym, unitDec)
                        : '—'}
                    </div>
                    <div
                      className={`text-[11px] font-mono mt-0.5 truncate ${
                        (quoteAnalysis?.l1_variance_pct || 0) > 5 ? 'text-amber-400' : 'text-emerald-400'
                      }`}
                    >
                      {quoteAnalysis
                        ? `${quoteAnalysis.l1_variance_pct >= 0 ? '+' : ''}${quoteAnalysis.l1_variance_pct}% vs. ZBC (${quoteAnalysis.l1_vendor?.split(' ')[0]})`
                        : 'Awaiting quotes'}
                    </div>
                  </div>

                  <div className="bg-gradient-to-br from-emerald-950/60 to-[#0E1525] border border-emerald-500/35 rounded-2xl p-3.5">
                    <div className="text-[10px] font-mono uppercase text-emerald-300 flex items-center gap-1">
                      <TrendingDown className="w-3 h-3" /> Identified Savings (Avg)
                    </div>
                    <div className="font-mono text-2xl font-extrabold text-emerald-300 mt-1">
                      ₹{quoteAnalysis ? quoteAnalysis.avg_savings_cr.toFixed(2) : '0.00'} Cr
                    </div>
                    <div className="text-[11px] text-emerald-200/80 font-mono mt-0.5">
                      L1 Savings: ₹{quoteAnalysis ? quoteAnalysis.l1_savings_cr.toFixed(2) : '0.00'} Cr
                    </div>
                  </div>

                  <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl p-3.5">
                    <div className="text-[10px] font-mono uppercase text-slate-400">
                      {shouldCost.lifecycle_years > 1
                        ? `${shouldCost.lifecycle_years}-Yr Program Impact`
                        : 'Package Scope & ZBC'}
                    </div>
                    <div className="font-mono text-2xl font-extrabold text-white mt-1">
                      {shouldCost.lifecycle_years > 1 && quoteAnalysis
                        ? `₹${quoteAnalysis.lifecycle_savings_cr.toFixed(2)} Cr`
                        : `₹${Number(shouldCost.total_package_cr || 0).toFixed(2)} Cr`}
                    </div>
                    <div className="text-[11px] text-slate-400 font-mono mt-0.5 truncate">
                      {shouldCost.scale_label}
                    </div>
                  </div>
                </div>
              )}

              <BlueprintInspector
                pack={activePack}
                blueprintUrl={blueprintUrl}
                itemMeta={
                  selectedSample ||
                  (extraction
                    ? { doc_code: extraction.document_id, title: extraction.document_title }
                    : null)
                }
                extraction={extraction}
                isScanning={pipeline[0].status === 'running'}
              />

              {shouldCost && simParams && (
                <CostWaterfallAndSimulator
                  pack={activePack}
                  shouldCost={shouldCost}
                  quoteAnalysis={quoteAnalysis}
                  simParams={simParams}
                  onSimChange={handleSimChange}
                  onLineItemChange={handleLineItemChange}
                  onResetSim={handleResetSim}
                  onExportBoq={handleExportBoq}
                  onImportBoq={handleImportBoq}
                  dna={dna}
                  clusterId={clusterId}
                  isRecalculating={isRecalculating}
                />
              )}

              {quoteAnalysis && (
                <QuoteForensicsPanel
                  pack={activePack}
                  quoteAnalysis={quoteAnalysis}
                  factPack={factPack}
                />
              )}
            </section>
          </div>
        )}
      </main>
    </div>
  );
}
