import { ENV } from '../config/env';
import type { CalibrationInfo, CaseId, StoredSamplePage } from '../types/telemetry';
import type { HealthStatus } from '../types/health';
import type { Observation, ObservationInput } from '../types/observations';

const API_URL = `${ENV.API_URL}/api/v1`;

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, options);
  if (!response.ok) throw new Error(`Error HTTP ${response.status} al consultar ${path}`);
  return response.json();
}

function post<T>(path: string, body: unknown): Promise<T> {
  return request(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

export const api = {
  getHealth: (signal?: AbortSignal) => request<HealthStatus>('/health', { signal }),
  getStoredSamples: async (day: string, caseId: CaseId | '', before: number | null, signal: AbortSignal) => {
    const start = new Date(`${day}T00:00:00`);
    const end = new Date(start);
    end.setDate(end.getDate() + 1);
    const query = new URLSearchParams({ start: start.toISOString(), end: end.toISOString() });
    if (caseId) query.set('case_id', caseId);
    if (before !== null) query.set('before', String(before));
    return request<StoredSamplePage>(`/telemetry/history?${query}`, { signal });
  },
  recordObservation: (observation: ObservationInput) => post<Observation>('/observations', observation),
  startCsiCalibration: (environment: string) =>
    post<CalibrationInfo>('/csi/csi_router/calibration', { environment }),
};
