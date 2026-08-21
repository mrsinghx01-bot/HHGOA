const API_BASE = '/api';

export async function checkHealth() {
  const r = await fetch(`${API_BASE}/health`);
  return r.json();
}

export async function getConfigStatus() {
  const r = await fetch(`${API_BASE}/config/status`);
  return r.json();
}

export async function queryRAG(query) {
  const r = await fetch(`${API_BASE}/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query }),
  });
  if (!r.ok) {
    const err = await r.json().catch(() => ({ detail: 'Request failed' }));
    throw new Error(err.detail || 'Query failed');
  }
  return r.json();
}

export async function transcribeAudio(audioBlob) {
  const formData = new FormData();
  formData.append('file', audioBlob, 'recording.webm');
  const r = await fetch(`${API_BASE}/transcribe`, {
    method: 'POST',
    body: formData,
  });
  if (!r.ok) {
    const err = await r.json().catch(() => ({ detail: 'Transcription failed' }));
    throw new Error(err.detail || 'Transcription failed');
  }
  return r.json();
}

export async function getAnalytics() {
  const r = await fetch(`${API_BASE}/analytics`);
  return r.json();
}
