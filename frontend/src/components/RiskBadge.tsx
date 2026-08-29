import React from 'react';

interface RiskBadgeProps {
  level: string;
  size?: 'sm' | 'md' | 'lg';
}

export const RiskBadge: React.FC<RiskBadgeProps> = ({ level, size = 'sm' }) => {
  if (!level) return null;

  const getStyle = (lvl: string) => {
    switch (lvl) {
      case 'NORMAL': return 'bg-[#E4F3EA] text-[#2E7D4F] before:bg-[#2E7D4F]';
      case 'WATCH': return 'bg-[#FBF3DC] text-[#C99A1D] before:bg-[#C99A1D]';
      case 'WARNING': return 'bg-[#FBEADC] text-[#C9682A] before:bg-[#C9682A]';
      case 'SEVERE': return 'bg-[#F8E1DF] text-[#A82420] before:bg-[#A82420]';
      default: return 'bg-[#EAEFEC] text-[#4B5C59] before:bg-[#4B5C59]';
    }
  };

  const getSize = (sz: string) => {
    switch (sz) {
      case 'lg': return 'px-4 py-1.5 text-[15px] before:w-2.5 before:h-2.5';
      case 'md': return 'px-3 py-1 text-[13px] before:w-2 before:h-2';
      default: return 'px-2.5 py-1 text-[12px] before:w-[7px] before:h-[7px]';
    }
  };

  return (
    <span className={`inline-flex items-center gap-[6px] rounded-full font-bold tracking-[0.02em] uppercase font-mono before:content-[''] before:rounded-full ${getStyle(level)} ${getSize(size)}`}>
      {level}
    </span>
  );
};