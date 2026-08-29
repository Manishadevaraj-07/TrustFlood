import React from 'react';
import { ShieldCheck, ShieldAlert, ShieldX } from 'lucide-react';
import { SensorStatus } from '../services/api';

const TrustBadge: React.FC<{ score: number }> = ({ score }) => {
  const isSuspicious = score < 80 && score >= 20;
  const isCritical = score < 20;

  let Icon = ShieldCheck;
  let colorClass = 'text-tn-riskLow bg-tn-riskLowTint border-tn-riskLow/30';
  let text = 'Trusted';

  if (isCritical) {
    Icon = ShieldX;
    colorClass = 'text-tn-riskSevere bg-tn-riskSevereTint border-tn-riskSevere/30';
    text = 'Untrusted';
  } else if (isSuspicious) {
    Icon = ShieldAlert;
    colorClass = 'text-tn-riskHigh bg-tn-riskHighTint border-tn-riskHigh/30';
    text = 'Suspicious';
  }

  return (
    <div className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border ${colorClass} font-mono text-[11px] font-bold tracking-wide uppercase`}>
      <Icon size={12} strokeWidth={3} />
      <span>{score.toFixed(0)}/100 {text}</span>
    </div>
  );
};

interface TrustFloodSensorCardProps {
  data: SensorStatus;
}

const TrustFloodSensorCard: React.FC<TrustFloodSensorCardProps> = ({ data }) => {
  const isCritical = data.trust_score < 20;

  return (
    <div className="card hover:border-tn-accent/40 transition-colors">
      <div className="flex justify-between items-start mb-4">
        <div>
          <div className="eyebrow mb-1 capitalize">{data.type.replace('_', ' ')} Sensor</div>
          <h3 className="m-0 text-lg font-display text-tn-primaryDark">{data.sensor}</h3>
        </div>
        <TrustBadge score={data.trust_score} />
      </div>

      <div className="grid grid-cols-2 gap-4 mt-5">
        <div>
          <div className="text-[11px] font-semibold text-tn-inkSoft mb-1 uppercase tracking-wide flex items-center gap-1">
            Raw Reading
          </div>
          <div className="font-mono text-2xl text-tn-ink opacity-60">
            {data.raw_value.toFixed(2)}
          </div>
        </div>

        <div>
          <div className="text-[11px] font-semibold text-tn-primaryDark mb-1 uppercase tracking-wide flex items-center gap-1">
            Trust-Weighted
          </div>
          <div className={`font-mono text-2xl font-bold ${isCritical ? 'text-tn-riskSevere' : 'text-tn-primaryDark'}`}>
            {data.feature_value.toFixed(2)}
          </div>
        </div>
      </div>

      <div className="mt-4 pt-4 border-t border-tn-border">
        <div className="flex justify-between items-center text-xs">
          <span className="font-semibold text-tn-inkSoft">ML FEATURE STATE</span>
          <span className="font-mono bg-tn-sunken px-1.5 py-0.5 rounded text-tn-ink">
            {isCritical ? 'DAMPED (IGNORED)' : 'ACTIVE (TRUSTED)'}
          </span>
        </div>
        
        {isCritical && (
          <div className="mt-2 text-xs text-tn-riskSevere bg-tn-riskSevereTint p-2 rounded">
            <strong>Action Taken:</strong> Reading ignored by ML model to prevent false flood prediction. {data.explanation}
          </div>
        )}
      </div>
    </div>
  );
};

export default TrustFloodSensorCard;