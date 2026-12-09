import type { TrialScenario } from '../types/observations';

export const SCENARIO_LABELS: Record<TrialScenario, string> = {
  present: 'Presencia',
  absent: 'Ausencia',
};

export const SCENARIOS: readonly TrialScenario[] = ['present', 'absent'];
