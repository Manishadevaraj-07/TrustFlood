import React from 'react';
import { SensorStatus } from '../services/api';
import { ShieldCheck, ShieldAlert, ShieldX } from 'lucide-react';

interface TrustCardProps {
  data: SensorStatus;
}

const TrustCard: React.FC<TrustCardProps> = ({ data }) => {
  const isSuspicious = data.trust_score < 80 && data.trust_score >= 20;
  const isCritical = data.trust_score < 20;

  let Icon = ShieldCheck;
  let badgeClass = 'bg-[#E4F3EA] text-[#2E7D4F] border-[#2E7D4F]/30';
  let statusText = 'TRUSTED';
  let valueColor = 'text-[#0E5C56]';

  if (isCritical) {
    Icon = ShieldX;
    badgeClass = 'bg-[#F8E1DF] text-[#A82420] border-[#A82420]/30';
    statusText = 'CRITICAL FAULT';
    valueColor = 'text-[#A82420]';
  } else if (isSuspicious) {
    Icon = ShieldAlert;
    badgeClass = 'bg-[#FBEADC] text-[#C9682A] border-[#C9682A]/30';
    statusText = 'SUSPICIOUS';
    valueColor = 'text-[#C9682A]';
  }

  return (
    <div className="card hover:border-[#C98A2E]/40 transition-colors">
      <div className="flex justify-between items-start mb-4">
        <div>
          <span className="eyebrow">{data.type.replace('_', ' ')} Sensor</span>
          <h3 className="m-0 text-lg font-serif">{data.sensor}</h3>
        </div>
        
        <div className={`inline-flex items-center gap-1.5 px-2 py-1 rounded-full border ${badgeClass} font-mono text-[11px] font-bold tracking-wide`}>
          <Icon size={12} strokeWidth={2.5} />
          <span>{data.trust_score.toFixed(0)}/100 {statusText}</span>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4 mt-5 mb-4">
        <div>
          <span className="text-[11px] font-bold text-[#4B5C59] uppercase tracking-wider mb-1 block">
            Raw Reading
          </span>
          <div className="font-mono text-2xl text-[#101E1C] opacity-60">
            {data.raw_value.toFixed(2)}
          </div>
        </div>

        <div>
          <span className="text-[11px] font-bold text-[#0E5C56] uppercase tracking-wider mb-1 block">
            Trust-Weighted
          </span>
          <div className={`font-mono text-2xl font-bold ${valueColor}`}>
            {data.feature_value.toFixed(2)}
          </div>
        </div>
      </div>

      <div className="pt-3 border-t border-[#D8E0DD]">
        <div className="flex justify-between items-start">
          <div className="flex-1 pr-4">
            <span className="text-[10px] font-mono text-[#4B5C59] uppercase tracking-wider block mb-1">Engine Reasoning</span>
            <div className="text-[12px] text-[#101E1C] leading-snug">
              {data.explanation}
            </div>
          </div>
          <div className="text-right">
            <span className="text-[10px] font-mono text-[#4B5C59] uppercase tracking-wider block mb-1">ML Status</span>
            <span className={`inline-block font-mono text-[10px] font-bold px-1.5 py-0.5 rounded ${isCritical ? 'bg-[#A82420] text-white' : 'bg-[#EAEFEC] text-[#101E1C]'}`}>
              {isCritical ? 'IGNORED' : 'ACTIVE'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TrustCard;