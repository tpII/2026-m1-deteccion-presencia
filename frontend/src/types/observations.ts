import type { CaseId } from './telemetry';

export type TrialScenario = 'absent' | 'present';

export interface ObservationInput {
  case_id: CaseId;
  environment: string;
  scenario: TrialScenario | null;
  observed_at: string;
}

export interface Observation extends ObservationInput {
  id: number;
  received_at: string;
}
