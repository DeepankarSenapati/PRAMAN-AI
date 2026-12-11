/**
 * Local API client & SSE stream consumer for Mahindra PRAMAN-AI backend (localhost:8000)
 */

export async function fetchHealth() {
  const res = await fetch('/api/health');
  if (!res.ok) throw new Error('Backend health check failed');
  return res.json();
}

export async function fetchParts() {
  const res = await fetch('/api/parts');
  if (!res.ok) throw new Error('Failed to load Mahindra part catalog');
  return res.json();
}

export async function fetchDna() {
  const res = await fetch('/api/dna');
  if (!res.ok) throw new Error('Failed to load Company DNA');
  return res.json();
}

export async function saveDna(dna) {
  const res = await fetch('/api/dna', {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(dna),
  });
  if (!res.ok) throw new Error('Failed to save Company DNA');
  return res.json();
}

export async function resetDna() {
  const res = await fetch('/api/dna/reset', { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset Company DNA');
  return res.json();
}

export async function recalculateZbc(payload) {
  const res = await fetch('/api/recalculate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Recalculation failed');
  return res.json();
}

export async function sendCopilotMessage(message, contextSnapshot, history) {
  const res = await fetch('/api/aven/chat', {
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

/**
 * Consume an SSE POST response cleanly with chunk buffering.
 */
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

export async function streamAnalyzeSample(partId, clusterId, onEvent) {
  const qs = clusterId ? `?cluster_override=${encodeURIComponent(clusterId)}` : '';
  const res = await fetch(`/api/aven/analyze-sample/${encodeURIComponent(partId)}${qs}`, {
    method: 'POST',
  });
  await consumeSseResponse(res, onEvent);
}

export async function streamAnalyzeUpload(formData, onEvent) {
  const res = await fetch('/api/aven/analyze-upload', {
    method: 'POST',
    body: formData,
  });
  await consumeSseResponse(res, onEvent);
}

export function formatInr(val) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—';
  return '₹' + Number(val).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

export function formatInrShort(val) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—';
  return '₹' + Number(val).toLocaleString('en-IN', { maximumFractionDigits: 0 });
}
