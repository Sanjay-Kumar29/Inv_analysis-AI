/**
 * API service for interacting with the FastAPI backend.
 * Uses VITE_API_BASE_URL or falls back to http://localhost:8000.
 */
export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/+$/, '');

/**
 * Initiates the streaming research pipeline.
 * Reads newline-delimited event streams and invokes onEvent for each step.
 */
export async function triggerResearchStream(company, onEvent, signal) {
  const response = await fetch(`${API_BASE_URL}/research`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ company: company.trim() }),
    signal
  });

  if (!response.ok) {
    let errorDetail = '';
    try {
      const errJson = await response.json();
      errorDetail = errJson.detail || JSON.stringify(errJson);
    } catch {
      errorDetail = await response.text();
    }
    throw new Error(`Backend Server Error (${response.status}): ${errorDetail || response.statusText}`);
  }

  if (!response.body) {
    throw new Error('ReadableStream not supported by this browser/connection.');
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder('utf-8');
  let buffer = '';

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split('\n');
    // Keep trailing incomplete chunk in buffer
    buffer = lines.pop() || '';

    for (const line of lines) {
      const trimmed = line.trim();
      if (!trimmed) continue;
      try {
        const event = JSON.parse(trimmed);
        onEvent(event);
      } catch (err) {
        console.warn('Failed to parse SSE event chunk:', trimmed, err);
      }
    }
  }

  // Handle any remaining buffered content
  if (buffer.trim()) {
    try {
      const event = JSON.parse(buffer.trim());
      onEvent(event);
    } catch (err) {
      console.warn('Failed to parse trailing SSE event chunk:', buffer, err);
    }
  }
}

/**
 * Fetches all past research reports summary index.
 */
export async function getHistory() {
  const response = await fetch(`${API_BASE_URL}/history`);
  if (!response.ok) {
    throw new Error(`Failed to retrieve report history: ${response.statusText}`);
  }
  return response.json();
}

/**
 * Fetches the latest full report for a specific company.
 */
export async function getReport(company) {
  const response = await fetch(`${API_BASE_URL}/report/${encodeURIComponent(company)}`);
  if (!response.ok) {
    throw new Error(`Report for '${company}' could not be retrieved (${response.status})`);
  }
  return response.json();
}

/**
 * Fetches historical sentiment records for trend visualization.
 */
export async function getSentiment(company) {
  const response = await fetch(`${API_BASE_URL}/sentiment/${encodeURIComponent(company)}`);
  if (!response.ok) {
    throw new Error(`Sentiment history for '${company}' could not be retrieved (${response.status})`);
  }
  return response.json();
}

/**
 * Tests connection to the backend service.
 */
export async function checkHealth() {
  try {
    const response = await fetch(`${API_BASE_URL}/`);
    return response.ok;
  } catch {
    return false;
  }
}
