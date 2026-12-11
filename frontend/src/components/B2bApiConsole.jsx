import React, { useEffect, useState } from 'react';
import {
  Check,
  Code2,
  Copy,
  KeyRound,
  Layers,
  Loader2,
  Play,
  Plus,
  Plug,
  Send,
  ShieldCheck,
  Terminal,
  Webhook,
} from 'lucide-react';
import {
  createV1Key,
  executeV1Audit,
  fetchV1AuditLogs,
  fetchV1Keys,
  fetchV1PackSchema,
} from '../api.js';

export default function B2bApiConsole({ packs = [], activePackId, pluginSdk }) {
  const [selectedPack, setSelectedPack] = useState(activePackId || 'build');
  const [keys, setKeys] = useState([]);
  const [activeKey, setActiveKey] = useState('pk_praman_mldl_lifespaces_local');
  const [newTenantName, setNewTenantName] = useState('');
  const [newErp, setNewErp] = useState('SAP S/4HANA / Procore Webhook');
  const [creatingKey, setCreatingKey] = useState(false);

  const [payloadText, setPayloadText] = useState('{}');
  const [runAiForensics, setRunAiForensics] = useState(false);
  const [executing, setExecuting] = useState(false);
  const [responseObj, setResponseObj] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);
  const [responseView, setResponseView] = useState('response'); // response | webhook | sdk
  const [snippetLang, setSnippetLang] = useState('curl'); // curl | python
  const [copiedId, setCopiedId] = useState(null);
  const [auditLogs, setAuditLogs] = useState([]);

  useEffect(() => {
    if (activePackId) setSelectedPack(activePackId);
  }, [activePackId]);

  const loadKeysAndLogs = async () => {
    try {
      const [kRes, lRes] = await Promise.all([fetchV1Keys(), fetchV1AuditLogs()]);
      setKeys(kRes.keys || []);
      if (kRes.keys?.length && !kRes.keys.some((k) => k.api_key === activeKey)) {
        setActiveKey(kRes.keys[0].api_key);
      }
      setAuditLogs(lRes.audit_logs || []);
    } catch (e) {
      setErrorMsg(e.message);
    }
  };

  useEffect(() => {
    loadKeysAndLogs();
  }, []);

  useEffect(() => {
    if (!selectedPack) return;
    fetchV1PackSchema(selectedPack)
      .then((res) => {
        const sampleReq = { ...res.sample_request, run_ai_forensics: runAiForensics };
        setPayloadText(JSON.stringify(sampleReq, null, 2));
        setResponseObj(null);
        setErrorMsg(null);
      })
      .catch((e) => setErrorMsg(e.message));
  }, [selectedPack]);

  const handleToggleAi = (checked) => {
    setRunAiForensics(checked);
    try {
      const parsed = JSON.parse(payloadText);
      parsed.run_ai_forensics = checked;
      setPayloadText(JSON.stringify(parsed, null, 2));
    } catch {
      // ignore invalid JSON while typing
    }
  };

  const handleCreateKey = async (e) => {
    e.preventDefault();
    if (!newTenantName.trim()) return;
    setCreatingKey(true);
    try {
      const res = await createV1Key({
        tenant_name: newTenantName.trim(),
        erp_connector: newErp,
      });
      setNewTenantName('');
      await loadKeysAndLogs();
      if (res.key?.api_key) setActiveKey(res.key.api_key);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setCreatingKey(false);
    }
  };

  const handleExecute = async () => {
    setExecuting(true);
    setErrorMsg(null);
    try {
      const parsed = JSON.parse(payloadText);
      const data = await executeV1Audit(parsed, activeKey);
      setResponseObj(data);
      setResponseView('response');
      await loadKeysAndLogs();
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setExecuting(false);
    }
  };

  const copyText = (id, text) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 1800);
  };

  const curlSnippet = `curl -X POST http://127.0.0.1:8000/api/v1/audit \\
  -H "Content-Type: application/json" \\
  -H "X-PRAMAN-API-Key: ${activeKey}" \\
  -d '${payloadText.replace(/\n\s*/g, ' ').slice(0, 620)}${payloadText.length > 620 ? ' ...' : ''}'`;

  const pythonSnippet = `import requests

resp = requests.post(
    "http://127.0.0.1:8000/api/v1/audit",
    headers={"X-PRAMAN-API-Key": "${activeKey}"},
    json={
        "pack_id": "${selectedPack}",
        "run_ai_forensics": ${runAiForensics ? 'True' : 'False'},
        "webhook_url": "https://erp.customer-enterprise.in/webhooks/praman-audit",
    },
)
audit = resp.json()
print(audit["recommended_action"], audit["should_cost"]["unit_should_cost"], audit["should_cost"]["unit_symbol"])`;

  return (
    <div className="space-y-4">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-[#141022] via-[#10182B] to-[#0E1525] border border-sky-500/30 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <Terminal className="w-5 h-5 text-sky-400" />
            <h2 className="text-base font-bold text-white">
              PRAMAN-AI External B2B SaaS, Headless REST API (v1) &amp; Plugin SDK Console
            </h2>
            <span className="inline-flex items-center gap-1 text-[10px] font-mono px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
              <ShieldCheck className="w-3 h-3" /> MULTI-TENANT LOCAL SANDBOX
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1 max-w-4xl">
            Integrate PRAMAN-AI straight into <strong className="text-slate-200">SAP S/4HANA, Procore, Oracle Primavera, or Guidewire</strong> via{' '}
            <code className="font-mono text-sky-300">POST /api/v1/audit</code>. Each B2B customer operates with an isolated local DNA Vault and zero cross-tenant leakage.
          </p>
        </div>
        <div className="flex items-center gap-2 font-mono text-[11px]">
          <span className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-700 text-sky-300">
            {packs.length} ACTIVE PLUGINS
          </span>
          <span className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-700 text-emerald-300">
            PRAMAN-XYZ READY
          </span>
        </div>
      </div>

      {errorMsg && (
        <div className="p-3 rounded-xl bg-rose-950/60 border border-rose-500/40 text-rose-200 text-xs flex items-center justify-between">
          <span>{errorMsg}</span>
          <button onClick={() => setErrorMsg(null)} className="font-mono text-xs text-rose-300 hover:text-white cursor-pointer">
            DISMISS
          </button>
        </div>
      )}

      {/* Row 1: Tenant Keys + Interactive API Playground */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        {/* Left: Tenant API Keys */}
        <div className="xl:col-span-4 bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden flex flex-col">
          <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
              <KeyRound className="w-4 h-4 text-amber-400" />
              Sovereign Tenant API Keys
            </span>
            <span className="font-mono text-[10px] text-slate-400">{keys.length} TENANTS</span>
          </div>

          <div className="p-3.5 space-y-2.5 flex-1">
            {keys.map((k) => {
              const selected = k.api_key === activeKey;
              return (
                <div
                  key={k.api_key}
                  onClick={() => setActiveKey(k.api_key)}
                  className={`p-3 rounded-xl border transition cursor-pointer ${
                    selected
                      ? 'bg-sky-500/10 border-sky-400/60'
                      : 'bg-slate-900/70 border-slate-800 hover:border-slate-700'
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="text-xs font-semibold text-white leading-snug">{k.tenant_name}</div>
                    <span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-emerald-300 shrink-0">
                      {k.calls_count} calls
                    </span>
                  </div>
                  <div className="text-[10px] text-slate-400 mt-0.5">{k.erp_connector}</div>
                  <div className="mt-2 flex items-center justify-between gap-2 bg-slate-950/90 border border-slate-800 rounded-lg px-2 py-1">
                    <code className="font-mono text-[10px] text-sky-300 truncate">{k.api_key}</code>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        copyText(k.api_key, k.api_key);
                      }}
                      className="text-slate-400 hover:text-white cursor-pointer"
                    >
                      {copiedId === k.api_key ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                    </button>
                  </div>
                </div>
              );
            })}

            <form onSubmit={handleCreateKey} className="pt-2 border-t border-slate-800/80 space-y-2">
              <div className="text-[10px] font-mono uppercase text-slate-400">Provision New B2B Customer Tenant</div>
              <input
                type="text"
                placeholder="e.g., Godrej Properties / L&T EPC"
                value={newTenantName}
                onChange={(e) => setNewTenantName(e.target.value)}
                className="w-full text-xs bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white placeholder-slate-500 focus:outline-none focus:border-sky-400"
              />
              <input
                type="text"
                placeholder="ERP Connector (SAP / Procore / Guidewire)"
                value={newErp}
                onChange={(e) => setNewErp(e.target.value)}
                className="w-full text-xs bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white placeholder-slate-500 focus:outline-none focus:border-sky-400"
              />
              <button
                type="submit"
                disabled={creatingKey || !newTenantName.trim()}
                className="w-full inline-flex items-center justify-center gap-1.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 disabled:opacity-40 text-xs font-semibold text-sky-300 transition cursor-pointer"
              >
                <Plus className="w-3.5 h-3.5" /> Generate Isolated Tenant Key
              </button>
            </form>
          </div>
        </div>

        {/* Right: Interactive POST /api/v1/audit Playground */}
        <div className="xl:col-span-8 bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden flex flex-col">
          <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <span className="font-mono text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">
                POST
              </span>
              <code className="font-mono text-xs text-white">/api/v1/audit</code>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <select
                value={selectedPack}
                onChange={(e) => setSelectedPack(e.target.value)}
                className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1 text-xs font-mono text-sky-300 cursor-pointer"
              >
                {packs.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.code} ({p.mahindra_entity})
                  </option>
                ))}
              </select>

              <label className="inline-flex items-center gap-1.5 text-[11px] text-slate-300 bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1 cursor-pointer">
                <input
                  type="checkbox"
                  checked={runAiForensics}
                  onChange={(e) => handleToggleAi(e.target.checked)}
                  className="accent-[#E31837]"
                />
                + Gemini 4 Hydrogen AI
              </label>

              <button
                onClick={handleExecute}
                disabled={executing}
                className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-[#E31837] hover:bg-[#c81530] disabled:opacity-50 text-xs font-bold text-white shadow-lg shadow-[#E31837]/25 transition cursor-pointer"
              >
                {executing ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Play className="w-3.5 h-3.5 fill-current" />}
                {executing ? 'Auditing...' : 'Execute Live Audit'}
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 divide-y lg:divide-y-0 lg:divide-x divide-slate-800/80 flex-1">
            {/* Request Editor */}
            <div className="p-3.5 flex flex-col gap-2">
              <div className="flex items-center justify-between text-[10px] font-mono uppercase text-slate-400">
                <span>JSON Request Body</span>
                <span className="text-sky-400">Header: X-PRAMAN-API-Key</span>
              </div>
              <textarea
                value={payloadText}
                onChange={(e) => setPayloadText(e.target.value)}
                spellCheck={false}
                className="flex-1 min-h-[270px] font-mono text-[11px] bg-slate-950 border border-slate-800 rounded-xl p-3 text-sky-200 focus:outline-none focus:border-sky-400 resize-none"
              />

              {/* Copyable SDK Snippets */}
              <div className="bg-slate-950/90 border border-slate-800 rounded-xl p-2.5 space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-1">
                    {['curl', 'python'].map((lang) => (
                      <button
                        key={lang}
                        onClick={() => setSnippetLang(lang)}
                        className={`px-2 py-0.5 rounded text-[10px] font-mono uppercase cursor-pointer ${
                          snippetLang === lang ? 'bg-sky-500/20 text-sky-300' : 'text-slate-500 hover:text-slate-300'
                        }`}
                      >
                        {lang}
                      </button>
                    ))}
                  </div>
                  <button
                    onClick={() => copyText('snippet', snippetLang === 'curl' ? curlSnippet : pythonSnippet)}
                    className="inline-flex items-center gap-1 text-[10px] font-mono text-slate-400 hover:text-white cursor-pointer"
                  >
                    {copiedId === 'snippet' ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                    {copiedId === 'snippet' ? 'Copied' : 'Copy Snippet'}
                  </button>
                </div>
                <pre className="font-mono text-[10px] text-slate-300 overflow-x-auto max-h-[100px] whitespace-pre-wrap">
                  {snippetLang === 'curl' ? curlSnippet : pythonSnippet}
                </pre>
              </div>
            </div>

            {/* Live Response / Webhook / Plugin SDK Viewer */}
            <div className="p-3.5 flex flex-col gap-2">
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-1">
                  {[
                    { id: 'response', label: 'HTTP Response', icon: Send },
                    { id: 'webhook', label: 'ERP Webhook', icon: Webhook },
                    { id: 'sdk', label: 'PRAMAN-XYZ SDK', icon: Plug },
                  ].map((t) => {
                    const Icon = t.icon;
                    return (
                      <button
                        key={t.id}
                        onClick={() => setResponseView(t.id)}
                        className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-[10px] font-mono uppercase cursor-pointer ${
                          responseView === t.id
                            ? 'bg-slate-800 text-white border border-slate-700'
                            : 'text-slate-400 hover:text-slate-200'
                        }`}
                      >
                        <Icon className="w-3 h-3" /> {t.label}
                      </button>
                    );
                  })}
                </div>
                {responseObj && (
                  <span className="font-mono text-[10px] text-emerald-400">
                    200 OK • {responseObj.latency_ms}ms
                  </span>
                )}
              </div>

              {responseView === 'sdk' ? (
                <div className="flex-1 bg-slate-950 border border-slate-800 rounded-xl p-3 overflow-y-auto max-h-[395px] space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] font-mono text-amber-300 font-semibold">
                      Drop-In Plugin Architecture: backend/packs/&lt;xyz&gt;_pack.py
                    </span>
                    <button
                      onClick={() => copyText('sdk', pluginSdk?.skeleton_snippet || '')}
                      className="text-[10px] font-mono text-sky-400 hover:text-white cursor-pointer"
                    >
                      {copiedId === 'sdk' ? 'Copied!' : 'Copy Skeleton'}
                    </button>
                  </div>
                  <pre className="font-mono text-[10px] text-emerald-200 whitespace-pre-wrap leading-relaxed">
                    {pluginSdk?.skeleton_snippet || ''}
                  </pre>
                  <div className="border-t border-slate-800 pt-2">
                    <div className="text-[10px] font-mono uppercase text-slate-400 mb-1.5">
                      Future PRAMAN-XYZ Vertical Expansion Roadmap
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5">
                      {(pluginSdk?.future_prospects_examples || []).map((ex) => (
                        <div key={ex.code} className="p-2 rounded-lg bg-slate-900 border border-slate-800">
                          <div className="font-mono text-[11px] font-bold text-sky-300">{ex.code}</div>
                          <div className="text-[10px] text-slate-300">{ex.entity}</div>
                          <div className="text-[10px] text-slate-500">{ex.scope}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ) : (
                <pre className="flex-1 min-h-[385px] max-h-[395px] overflow-auto font-mono text-[11px] bg-slate-950 border border-slate-800 rounded-xl p-3 text-emerald-300">
                  {responseObj
                    ? JSON.stringify(
                        responseView === 'webhook' ? responseObj.webhook_preview : responseObj,
                        null,
                        2
                      )
                    : '// Click "Execute Live Audit" to run POST /api/v1/audit locally\n// and inspect deterministic INR math + SAP/Procore webhook output.'}
                </pre>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Row 2: Recent Local API Audit Execution Log */}
      <div className="bg-[#0E1525] border border-slate-800/90 rounded-2xl overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800 bg-[#111A2E] flex items-center justify-between">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
            <Code2 className="w-4 h-4 text-emerald-400" />
            Live Local API Audit Ledger (Stored in backend/data/b2b_tenants.json)
          </span>
          <span className="font-mono text-[10px] text-slate-400">{auditLogs.length} RECENT AUDITS</span>
        </div>
        {auditLogs.length === 0 ? (
          <div className="p-6 text-center text-xs text-slate-500">
            No API audits executed yet in this local workspace. Click <strong className="text-slate-300">Execute Live Audit</strong> above to record your first audit event.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-[10px] font-mono uppercase text-slate-400 bg-slate-900/50">
                  <th className="py-2 px-4">Audit ID</th>
                  <th className="py-2 px-4">Tenant</th>
                  <th className="py-2 px-4">Plugin</th>
                  <th className="py-2 px-4">Should-Cost</th>
                  <th className="py-2 px-4 text-right">L1 Variance</th>
                  <th className="py-2 px-4 text-right">Savings</th>
                  <th className="py-2 px-4">Verdict Action</th>
                  <th className="py-2 px-4 text-right">Latency</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {auditLogs.map((log) => (
                  <tr key={log.audit_id} className="hover:bg-slate-800/30">
                    <td className="py-2.5 px-4 font-mono text-sky-300">{log.audit_id}</td>
                    <td className="py-2.5 px-4 text-slate-200">{log.tenant_name}</td>
                    <td className="py-2.5 px-4 font-mono text-[11px] text-amber-300">{log.pack_code}</td>
                    <td className="py-2.5 px-4 font-mono text-white">{log.should_cost}</td>
                    <td className="py-2.5 px-4 text-right font-mono text-rose-300">
                      {log.l1_variance_pct >= 0 ? '+' : ''}{log.l1_variance_pct}%
                    </td>
                    <td className="py-2.5 px-4 text-right font-mono font-bold text-emerald-400">
                      ₹{log.savings_cr} Cr
                    </td>
                    <td className="py-2.5 px-4 font-mono text-[10px] text-slate-300">{log.recommended_action}</td>
                    <td className="py-2.5 px-4 text-right font-mono text-slate-400">{log.latency_ms}ms</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
