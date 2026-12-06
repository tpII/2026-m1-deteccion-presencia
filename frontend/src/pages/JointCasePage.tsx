import { Radio, Share2, Wifi } from 'lucide-react';
import { GlassPanel } from '../components/ui/GlassPanel';
import { DigitalSignalChart } from '../components/charts/DigitalSignalChart';
import { IndicatorChart } from '../components/charts/IndicatorChart';
import { CalibrationPanel } from '../components/signal/CalibrationPanel';
import { EnvironmentField, useTrialEnvironment } from '../components/system/EnvironmentField';
import { LiveTrialControls } from '../components/system/LiveTrialControls';
import { SensorTopicStatus } from '../components/system/SensorTopicStatus';
import { useTelemetry } from '../hooks/useTelemetry';
import type { CaseCurrentStatus } from '../types/telemetry';

function SensorReadings({ status }: { status?: CaseCurrentStatus }) {
  const latency = status?.current_latency_ms ?? 0;
  return (
    <dl className="method-readings">
      <div><dt>Muestras recibidas</dt><dd>{status?.total_samples ?? 0}</dd></div>
      <div><dt>Latencia</dt><dd>{status?.is_connected && latency !== 0 ? `${latency} ms` : 'Sin medir'}</dd></div>
    </dl>
  );
}

export function JointCasePage() {
  const { getCaseStatus, getCaseData } = useTelemetry();
  const [environment, setEnvironment] = useTrialEnvironment('combined');
  const pirStatus = getCaseStatus('pir');
  const csiStatus = getCaseStatus('csi_router');
  const pir = getCaseData('pir');
  const csi = getCaseData('csi_router');
  const features = csi?.features;
  const connectedCount = Number(Boolean(pirStatus?.is_connected)) + Number(Boolean(csiStatus?.is_connected));

  return (
    <div className="page-stack joint-page">
      <GlassPanel className="joint-overview">
        <div className="joint-overview-heading">
          <h1><Share2 size={16} /> PIR + CSI</h1>
          <span className="glass-badge">{connectedCount} de 2 sensores en línea</span>
        </div>
        <div className="sensor-topics">
          <SensorTopicStatus caseId="pir" connected={pirStatus?.is_connected ?? false} />
          <SensorTopicStatus caseId="csi_router" connected={csiStatus?.is_connected ?? false} />
        </div>
      </GlassPanel>

      <GlassPanel className="joint-preparation">
        <div className="joint-preparation-heading">
          <h2>Preparar la prueba conjunta</h2>
          <p>PIR y CSI comparten el ambiente de esta prueba.</p>
        </div>
        <div className="grid-2 joint-preparation-controls">
          <div className="trial-form trial-environment">
            <EnvironmentField value={environment} onChange={setEnvironment} required={false} />
          </div>
          <section className="joint-calibration" aria-label="Calibración CSI de la prueba conjunta">
            <h3>Calibración CSI</h3>
            <CalibrationPanel calibration={csi?.calibration}
              connected={csiStatus?.is_connected ?? false} environment={environment.trim()} />
          </section>
        </div>
      </GlassPanel>

      <div className="joint-sensors joint-chart-section" id="senales-en-vivo">
        <section className="glass-panel joint-sensor" aria-label="PIR en la prueba conjunta">
          <header className="joint-sensor-heading">
            <h2><Radio size={18} /> PIR — Movimiento</h2>
            <SensorReadings status={pirStatus} />
          </header>
          <LiveTrialControls caseId="pir" status={pirStatus} environment={environment}>
            <div className="joint-signal">
              <DigitalSignalChart points={pir?.raw_points ?? []} title="Salida digital del PIR" height="var(--joint-signal-height)" />
            </div>
          </LiveTrialControls>
        </section>

        <section className="glass-panel joint-sensor" aria-label="CSI en la prueba conjunta">
          <header className="joint-sensor-heading">
            <h2><Wifi size={18} /> CSI — Presencia</h2>
            <SensorReadings status={csiStatus} />
          </header>
          <LiveTrialControls caseId="csi_router" status={csiStatus} calibration={csi?.calibration}
            environment={environment}>
            <div className="joint-signal joint-csi-indicators">
              <IndicatorChart title="Movimiento del canal" points={csi?.movement_points ?? []}
                threshold={features?.movement_threshold} height="var(--joint-signal-height)" />
              <IndicatorChart title="Forma del canal" points={csi?.shape_points ?? []}
                threshold={features?.shape_threshold} height="var(--joint-signal-height)" />
            </div>
          </LiveTrialControls>
          {csi?.calibration?.state !== 'calibrado' && (
            <p className="muted">Las marcas de CSI se habilitan al terminar la calibración.</p>
          )}
        </section>
      </div>
    </div>
  );
}
