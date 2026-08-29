import React from 'react';

interface StorageGaugeProps {
  percent: number;
  riskLevel: string;
  size?: 'md' | 'lg';
}

const StorageGauge: React.FC<StorageGaugeProps> = ({ percent, riskLevel, size = 'md' }) => {
  const getRiskColor = (lvl: string) => {
    switch (lvl) {
      case 'NORMAL': return '#2E7D4F';
      case 'WATCH': return '#C99A1D';
      case 'WARNING': return '#C9682A';
      case 'SEVERE': return '#A82420';
      default: return '#0E5C56';
    }
  };

  const clampedPercent = Math.min(100, Math.max(0, percent));
  
  return (
    <div className="flex items-center gap-4">
      <div 
        className={`gauge ${size === 'lg' ? 'w-[26px] h-[120px]' : 'w-[18px] h-[56px]'}`}
        style={{ 
          '--gauge-fill': `${clampedPercent}%`, 
          '--gauge-color': getRiskColor(riskLevel) 
        } as React.CSSProperties}
      />
      <div className="font-mono text-[13px] text-[#4B5C59]">
        Storage
        <strong className="block text-[20px] text-[#101E1C] mt-0.5">{percent.toFixed(1)}%</strong>
      </div>
    </div>
  );
};

export default StorageGauge;