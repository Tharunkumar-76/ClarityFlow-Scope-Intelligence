const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

export async function analyzeClientRequest({ projectName, clientName, rawText, currency = 'USD' }) {
  const res = await fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      project_name: projectName,
      client_name: clientName,
      raw_text: rawText,
      currency,
    }),
  });
  if (!res.ok) throw new Error(`Analysis failed (${res.status})`);
  return res.json();
}

export async function checkScopeCreep({ projectName, confirmedRequirements, newRequest, hourlyRate = 100 }) {
  const res = await fetch(`${API_BASE}/scope-check`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      project_name: projectName,
      confirmed_requirements: confirmedRequirements,
      new_request: newRequest,
      hourly_rate: hourlyRate,
    }),
  });
  if (!res.ok) throw new Error(`Scope check failed (${res.status})`);
  return res.json();
}
