import React from 'react';
import { PredictionResult } from '../services/api';
import { RiskBadge } from './RiskBadge';
import { AlertCircle } from 'lucide-react';

interface PredictionPanelProps {
  prediction: PredictionResult | null;
}

const PredictionPanel: React.FC<PredictionPanelProps> = ({ prediction }) => {
  if (!prediction) return null;

  return (
    <div className="card border-l-4" style={{ 
      borderLeftColor: 
        prediction.risk_level === 'NORMAL' ? '#2E7D4F' :
        prediction.risk_level === 'WATCH' ? '#C99A1D' :
        prediction.risk_level === 'WARNING' ? '#C9682A' : '#A82420'
    }}>
      <div className="flex flex-col md:flex-row items-center justify-between gap-6">
        
        <div className="flex-1 w-full">
          <div className="eyebrow mb-2">Global ML Flood Risk Prediction</div>
          <div className="flex items-center gap-4 mb-2">
            <RiskBadge level={prediction.risk_level} size="lg" />
            <div className="text-[13px] text-[#4B5C59] font-mono">
              Confidence: <strong className="text-[#101E1C]">{prediction.confidence.toFixed(1)}%</strong>
            </div>
          </div>
        </div>
        
        <div className="flex-1 w-full md:border-l border-[#D8E0DD] md:pl-6">
          <div className="bg-[#EAEFEC] rounded-lg p-3">
            <div className="flex items-start gap-2">
              <AlertCircle size={16} className="text-[#0E5C56] mt-0.5 shrink-0" />
              <div>
                <span className="text-[12px] font-bold text-[#0E5C56] uppercase tracking-wider block mb-1">Model Explanation</span>
                <p className="text-[13px] text-[#101E1C] font-mono leading-relaxed m-0">
                  {prediction.explanation}
                </p>
                {prediction.active_alerts.length > 0 && (
                  <div className="mt-2 text-[12px] text-[#A82420] font-semibold flex flex-col gap-1">
                    {prediction.active_alerts.map((alert, i) => (
                      <span key={i}>⚠️ {alert}</span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};

export default PredictionPanel;