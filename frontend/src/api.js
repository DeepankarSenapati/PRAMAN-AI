/**
 * PRAMAN-AI v2.0 Multi-Vertical API Client & SSE Stream Consumer (100% Local)
 */

export async function fetchHealth() {
  const res = await fetch('/api/health');
  if (!res.ok) throw new Error('Backend health check failed');
  return res.json();
}

export async function fetchPacks() {
  const res = await fetch('/api/packs');
  if (!res.ok) throw new Error('Failed to load registered PRAMAN plugins');
  return res.json();
}

export async function fetchPortfolioSummary() {
  const res = await fetch('/api/portfolio/summary');
  if (!res.ok) throw new Error('Failed to load cross-vertical portfolio summary');
  return res.json();
}

export async function fetchPackSamples(packId) {
  const res = await fetch(`/api/packs/${encodeURIComponent(packId)}/samples`);
  if (!res.ok) throw new Error(`Failed to load samples for pack '${packId}'`);
  return res.json();
}

export async function fetchPackDna(packId) {
  const res = await fetch(`/api/packs/${encodeURIComponent(packId)}/dna`);
  if (!res.ok) throw new Error(`Failed to load DNA Vault for '${packId}'`);
  return res.json();
}

export async function savePackDna(packId, dna) {
  const res = await fetch(`/api/packs/${encodeURIComponent(packId)}/dna`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(dna),
  });
  if (!res.ok) throw new Error('Failed to save DNA Vault');
  return res.json();
}

export async function resetPackDna(packId) {
  const res = await fetch(`/api/packs/${encodeURIComponent(packId)}/dna/reset`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to reset DNA Vault');
  return res.json();
}

export function getDnaExportUrl(packId, format = 'xlsx') {
  return `/api/packs/${encodeURIComponent(packId)}/dna/export?format=${encodeURIComponent(format)}`;
}

export async function importPackDnaSpreadsheet(packId, file) {
  const fd = new FormData();
  fd.append('file', file);
  const res = await fetch(`/api/packs/${encodeURIComponent(packId)}/dna/import`, {
    method: 'POST',
    body: fd,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to import DNA spreadsheet');
  }
  return res.json();
}

export async function recalculatePack(packId, params, vendorQuotes = []) {
  const res = await fetch(`/api/packs/${encodeURIComponent(packId)}/recalculate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ params, vendor_quotes: vendorQuotes }),
  });
  if (!res.ok) throw new Error('Deterministic recalculation failed');
  return res.json();
}

export async function exportBoqSpreadsheet(packId, title, params, vendorQuotes, format = 'xlsx') {
  const res = await fetch(
    `/api/packs/${encodeURIComponent(packId)}/boq/export?format=${encodeURIComponent(format)}`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, params, vendor_quotes: vendorQuotes }),
    }
  );
  if (!res.ok) throw new Error('Failed to export BOQ spreadsheet');
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `PRAMAN-${packId.toUpperCase()}-Audit.${format}`;
  a.click();
  URL.revokeObjectURL(url);
}

export async function importBoqSpreadsheet(packId, clusterId, file) {
  const fd = new FormData();
  fd.append('cluster_id', clusterId);
  fd.append('file', file);
  const res = await fetch(`/api/packs/${encodeURIComponent(packId)}/boq/import`, {
    method: 'POST',
    body: fd,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to import BOQ spreadsheet');
  }
  return res.json();
}

export async function sendCopilotMessage(packId, message, contextSnapshot, history) {
  const res = await fetch(`/api/packs/${encodeURIComponent(packId)}/aven/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message,
      context_snapshot: contextSnapshot,
      history,
    }),
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err || 'Copilot request failed');
  }
  return res.json();
}

// ---------------------------------------------------------------------------
// SSE Stream Consumer for Aven-M Multi-Agent Pipeline
// ---------------------------------------------------------------------------

async function consumeSseResponse(res, onEvent) {
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(txt || `HTTP ${res.status}`);
  }
  const reader = res.body.getReader();
  const decoder = new TextDecoder('utf-8');
  let buffer = '';

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const parts = buffer.split('\n\n');
    buffer = parts.pop() || '';

    for (const block of parts) {
      let eventType = 'message';
      let dataStr = '';
      for (const line of block.split('\n')) {
        if (line.startsWith('event:')) {
          eventType = line.slice(6).trim();
        } else if (line.startsWith('data:')) {
          dataStr += line.slice(5).trim();
        }
      }
      if (dataStr) {
        try {
          onEvent(eventType, JSON.parse(dataStr));
        } catch {
          onEvent(eventType, { raw: dataStr });
        }
      }
    }
  }
}

export async function streamAnalyzeSample(packId, sampleId, clusterId, onEvent) {
  const qs = clusterId ? `?cluster_override=${encodeURIComponent(clusterId)}` : '';
  const res = await fetch(
    `/api/packs/${encodeURIComponent(packId)}/aven/analyze-sample/${encodeURIComponent(sampleId)}${qs}`,
    { method: 'POST' }
  );
  await consumeSseResponse(res, onEvent);
}

export async function streamAnalyzeUpload(packId, formData, onEvent) {
  const res = await fetch(`/api/packs/${encodeURIComponent(packId)}/aven/analyze-upload`, {
    method: 'POST',
    body: formData,
  });
  await consumeSseResponse(res, onEvent);
}

// ---------------------------------------------------------------------------
// B2B Headless REST API v1 Console Clients
// ---------------------------------------------------------------------------

export async function fetchV1PackSchema(packId) {
  const res = await fetch(`/api/v1/packs/${encodeURIComponent(packId)}/schema`);
  if (!res.ok) throw new Error('Failed to load v1 pack schema');
  return res.json();
}

export async function fetchV1Keys() {
  const res = await fetch('/api/v1/keys');
  if (!res.ok) throw new Error('Failed to load B2B API keys');
  return res.json();
}

export async function createV1Key(payload) {
  const res = await fetch('/api/v1/keys', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Failed to create tenant API key');
  return res.json();
}

export async function fetchV1AuditLogs() {
  const res = await fetch('/api/v1/audit-logs');
  if (!res.ok) throw new Error('Failed to load API audit logs');
  return res.json();
}

export async function executeV1Audit(payload, apiKey) {
  const res = await fetch('/api/v1/audit', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(apiKey ? { 'X-PRAMAN-API-Key': apiKey } : {}),
    },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
  return data;
}

// ---------------------------------------------------------------------------
// INR & Multi-Vertical Unit Formatting Helpers
// ---------------------------------------------------------------------------

export function formatInr(val, decimals = 2) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—';
  return (
    '₹' +
    Number(val).toLocaleString('en-IN', {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    })
  );
}

export function formatInrShort(val) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—';
  return '₹' + Number(val).toLocaleString('en-IN', { maximumFractionDigits: 0 });
}

export function formatUnitValue(val, unitSymbol = '₹/unit', decimals = 2) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—';
  const numStr = Number(val).toLocaleString('en-IN', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
  if (unitSymbol === '₹ Cr/MW') {
    return `₹${numStr} Cr/MW`;
  }
  const suffix = unitSymbol.startsWith('₹') ? unitSymbol.slice(1) : ` ${unitSymbol}`;
  return `₹${numStr}${suffix}`;
}
