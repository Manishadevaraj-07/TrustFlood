import React, { useEffect, useState } from 'react';
import { DamObservation, fetchDams, fetchDamPrediction, DamPrediction } from '../services/api';
import { RiskBadge } from '../components/RiskBadge';
import { ShieldCheck, Clock, CheckCircle2 } from 'lucide-react';

const AlertsPage: React.FC = () => {
  const [dams, setDams] = useState<DamObservation[]>([]);
  const [predictions, setPredictions] = useState<Record<string, DamPrediction>>({});
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());
  const [loading, setLoading] = useState<boolean>(true);

  const loadData = async () => {
    try {
      const damList = await fetchDams();
      setDams(damList);

      const preds: Record<string, DamPrediction> = {};
      for (const d of damList) {
        try {
          const p = await fetchDamPrediction(d.dam_id);
          preds[d.dam_id] = p;
        } catch (err) {
          // ignore single dam error
        }
      }
      setPredictions(preds);
      setLastUpdate(new Date());
    } catch (e) {
      console.error("Failed to load data for AlertsPage", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, []);

  // Filter dams with elevated or watch risks
  const elevatedDams = dams.filter(d => {
    const p = predictions[d.dam_id];
    return p && (p.risk_level === 'WARNING' || p.risk_level === 'CRITICAL' || p.risk_level === 'WATCH');
  });

  return (
    <div className="max-w-[1180px] mx-auto w-full px-6 py-8 pb-16">
      
      {/* Header */}
      <div className="flex justify-between items-end mb-6">
        <div>
          <div className="eyebrow">Public Safety & State Incident Command</div>
          <h1 className="text-[28px] font-display text-[#093F3B] m-0">Statewide Dam Flood Alerts</h1>
        </div>
        <div className="text-[12px] text-[#4B5C59] font-mono flex items-center gap-1.5">
          <Clock size={14} />
          Synced: {lastUpdate.toLocaleTimeString()}
        </div>
      </div>

      {loading ? (
        <div className="p-12 text-center text-[#4B5C59] font-mono">Evaluating statewide dam risk alerts...</div>
      ) : (
        <>
          {/* Main Summary Banner */}
          <div className="card border-l-4 border-l-[#0E5C56] bg-white mb-8">
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
              <div>
                <span className="text-[11px] font-mono uppercase text-[#4B5C59]">Monitored Stations</span>
                <h2 className="text-[22px] font-display text-[#093F3B] m-0 mt-1">
                  {dams.length} Major Dam Stations Monitored
                </h2>
                <p className="text-xs text-[#4B5C59] font-mono m-0 mt-1">
                  {elevatedDams.length > 0 
                    ? `⚠️ ${elevatedDams.length} station(s) currently require elevated observation.`
                    : '✅ All dam stations operating under Normal parameter limits.'}
                </p>
              </div>

              <div className="bg-[#EAEFEC] px-4 py-2 rounded font-mono text-xs text-[#0E5C56] flex items-center gap-1.5">
                <ShieldCheck size={16} />
                <span>Source: TN AGRISNET + ML Cascade Model</span>
              </div>
            </div>
          </div>

          {/* Dam Risk Alert Cards */}
          <div className="space-y-6">
            {dams.map((dam) => {
              const pred = predictions[dam.dam_id];
              const risk = pred ? pred.risk_level : 'NORMAL';

              return (
                <div 
                  key={dam.dam_id} 
                  className={`card border-l-4 ${
                    risk === 'CRITICAL' ? 'border-l-[#A82420] bg-[#FFF8F8]' :
                    risk === 'WARNING' ? 'border-l-[#C9682A] bg-[#FFFBF0]' :
                    risk === 'WATCH' ? 'border-l-[#C99A1D] bg-[#FFFFF5]' :
                    'border-l-[#2E7D4F] bg-white'
                  }`}
                >
                  <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-4">
                    <div>
                      <div className="eyebrow">{dam.district} District • {dam.river_basin} Basin</div>
                      <h3 className="text-xl font-display text-[#093F3B] m-0">{dam.name}</h3>
                    </div>

                    <div className="flex items-center gap-3">
                      <RiskBadge level={risk} size="md" />
                      <span className="text-xs font-mono font-bold text-[#093F3B]">
                        Confidence: {pred ? `${pred.confidence.toFixed(1)}%` : '--'}
                      </span>
                    </div>
                  </div>

                  <p className="text-xs font-mono text-[#101E1C] bg-[#F8FAF9] p-3 rounded border border-[#D8E0DD] mb-4 m-0 leading-relaxed">
                    {pred ? pred.explanation : 'No prediction narrative available.'}
                  </p>

                  <div className="border-t border-[#D8E0DD]/60 pt-3">
                    <span className="text-[11px] font-mono font-bold uppercase text-[#0E5C56] block mb-2">
                      Standard Recommended Actions:
                    </span>
                    <ul className="m-0 pl-0 list-none grid grid-cols-1 md:grid-cols-2 gap-2 text-xs font-sans text-[#101E1C]">
                      {pred && pred.recommended_actions.map((action, i) => (
                        <li key={i} className="flex items-center gap-2 bg-white p-2 rounded border border-[#D8E0DD]/40">
                          <CheckCircle2 size={14} className="text-[#0E5C56] shrink-0" />
                          <span>{action}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              );
            })}
          </div>
        </>
      )}

    </div>
  );
};

export default AlertsPage;
