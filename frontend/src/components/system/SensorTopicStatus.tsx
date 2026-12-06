import { CASE_LABELS } from '../../config/cases';
import type { CaseId } from '../../types/telemetry';
import { StatusBadge } from '../ui/StatusBadge';

const TOPICS: Record<CaseId, string> = {
  pir: 'sensores/pir/estado_esp32',
  csi_router: 'sensores/csi/estado_esp32',
};

export function SensorTopicStatus({ caseId, connected }: { caseId: CaseId; connected: boolean }) {
  return (
    <div className="sensor-topic" role="status">
      <StatusBadge label={`${CASE_LABELS[caseId]} · ${connected ? 'Online' : 'Offline'}`}
        variant={connected ? 'live' : 'error'} />
      <code>{TOPICS[caseId]}</code>
    </div>
  );
}
