import React from 'react';
import { SensorStatus } from '../services/api';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { ShieldAlert } from 'lucide-react';

interface TelemetryChartProps {
  data: SensorStatus;
}

const TelemetryChart: React.FC<TelemetryChartProps> = ({ data }) => {
  const isSuspicious = data.trust_score < 80;
  
  // Format data for Recharts
  const chartData = data.history.map(h => ({
    time: new Date(h.timestamp).toLocaleTimeString([], { hour12: false, minute: '2-digit', second: '2-digit' }),
    Raw: h.raw,
    Trusted: h.feature
  }));

  return (
    <div className="card flex flex-col h-[320px]">
      <div className="flex justify-between items-start mb-4">
        <div>
          <div className="eyebrow mb-1 capitalize">{data.type.replace('_', ' ')} Sensor</div>
          <h3 className="m-0 text-lg font-display text-tn-primaryDark">{data.sensor}</h3>
        </div>
        <div className="text-right">
          <p className="text-2xl font-mono font-bold text-tn-primaryDark">{data.feature_value.toFixed(1)}</p>
          {isSuspicious && (
            <div className="flex items-center gap-1 text-tn-riskSevere text-xs mt-1 bg-tn-riskSevereTint px-2 py-0.5 rounded">
              <ShieldAlert size={12} />
              <span className="font-mono font-bold">{data.trust_score.toFixed(0)} Trust</span>
            </div>
          )}
        </div>
      </div>
      
      <div className="flex-1 w-full min-h-0 mt-2">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData} margin={{ top: 5, right: 5, left: -20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#D8E0DD" vertical={false} />
            <XAxis dataKey="time" stroke="#4B5C59" fontSize={10} tickMargin={8} fontFamily="IBM Plex Mono" />
            <YAxis stroke="#4B5C59" fontSize={10} tickFormatter={(val) => val.toFixed(0)} fontFamily="IBM Plex Mono" />
            <Tooltip 
              contentStyle={{ backgroundColor: '#FFFFFF', borderColor: '#D8E0DD', fontSize: '12px', boxShadow: '0 4px 12px rgba(16, 30, 28, 0.05)', borderRadius: '8px' }}
              itemStyle={{ fontFamily: 'IBM Plex Mono' }}
            />
            {/* Raw data shown as a dotted gray line */}
            <Line type="monotone" dataKey="Raw" stroke="#4B5C59" strokeWidth={2} strokeDasharray="4 4" dot={false} isAnimationActive={false} />
            {/* Trusted feature shown as solid bold line */}
            <Line type="monotone" dataKey="Trusted" stroke={isSuspicious ? "#A82420" : "#0E5C56"} strokeWidth={3} dot={false} isAnimationActive={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default TelemetryChart;