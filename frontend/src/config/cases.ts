import type { CaseId } from '../types/telemetry';

// La pantalla principal compara estas dos fuentes; no es un tercer sensor.
export const ACTIVE_CASES = ['pir', 'csi_router'] as const;

export const CASE_LABELS: Record<CaseId, string> = {
  pir: 'PIR',
  csi_router: 'CSI Router',
};
