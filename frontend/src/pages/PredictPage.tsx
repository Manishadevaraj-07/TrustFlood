import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { 
  DamObservation, 
  DamPrediction, 
  SensorStatus, 
  fetchDams, 
  fetchDamDetails, 
  fetchDamPrediction, 
  fetchStatus, 
  resetSensors 
} from '../services/api';
import { RiskBadge } from '../components/RiskBadge';
import TrustCard from '../components/TrustCard';
import DemoControls from '../components/DemoControls';
import { ShieldCheck, ArrowDownRight, AlertTriangle, Layers, Navigation, Activity } from 'lucide-react';

const PredictPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const selectedDamId = searchParams.get('dam') || 'METTUR';

  const [dams, setDams] = useState<DamObservation[]>([]);
  const [selectedDam, setSelectedDam] = useState<DamObservation | null>(null);
  const [prediction, setPrediction] = useState<DamPrediction | null>(null);
  const [demoSensors, setDemoSensors] = useState<SensorStatus[]>([]);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());
  const [loading, setLoading] = useState<boolean>(true);

  const loadData = async () => {
    try {
      const allDams = await fetchDams();
      setDams(allDams);

      const damObs = await fetchDamDetails(selectedDamId);
      setSelectedDam(damObs);

      const pred = await fetchDamPrediction(selectedDamId);
      setPrediction(pred);

      const sensors = await fetchStatus();
      setDemoSensors(sensors);

      setLastUpdate(new Date());
    } catch (e) {
      console.error("Failed to load dam prediction data", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 3000);
    return () => clearInterval(interval);
  }, [selectedDamId]);

  const handleDamChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setSearchParams({ dam: e.target.value });
  };

  const handleResetDemo = async () => {
    await resetSensors();
    await loadData();
  };

  return (
    <div className="max-w-[1180px] mx-auto w-full px-6 py-8 pb-16">
      
      {/* Header & Dam Selector */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-end gap-4 mb-6">
        <div>
          <div className="eyebrow">Random Forest ML & Upstream Flow Routing</div>
          <h1 className="text-[28px] font-display m-0 text-[#093F3B]">Dam Prediction & Telemetry Diagnostics</h1>
        </div>

        {/* Dam Selector Dropdown */}
        <div className="flex items-center gap-3 bg-white p-2.5 rounded-lg border border-[#D8E0DD] shadow-sm">
          <label className="text-[12px] font-mono font-bold text-[#0E5C56] uppercase">Select Dam:</label>
          <select 
            value={selectedDamId} 
            onChange={handleDamChange}
            className="font-display font-semibold text-[#093F3B] bg-transparent border-none outline-none cursor-pointer pr-4"
          >
            {dams.map(d => (
              <option key={d.dam_id} value={d.dam_id}>
                {d.name} ({d.district})
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading || !selectedDam || !prediction ? (
        <div className="p-12 text-center text-[#4B5C59] font-mono">Running hydrological inference and trust calculations...</div>
      ) : (
        <>
          {/* Main ML Prediction Result Banner */}
          <div className="card border-l-4 mb-8 bg-white" style={{
            borderLeftColor: 
              prediction.risk_level === 'NORMAL' ? '#2E7D4F' :
              prediction.risk_level === 'WATCH' ? '#C99A1D' :
              prediction.risk_level === 'WARNING' ? '#C9682A' : '#A82420'
          }}>
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
              
              <div className="space-y-2 flex-1">
                <div className="flex items-center gap-3">
                  <span className="text-[12px] font-mono font-bold uppercase text-[#4B5C59]">Random Forest Risk Assessment</span>
                  <RiskBadge level={prediction.risk_level} size="lg" />
                </div>
                <h2 className="text-[24px] font-display m-0 text-[#093F3B]">
                  {selectedDam.name} — {selectedDam.district} District
                </h2>
                <p className="text-[13px] text-[#4B5C59] font-mono leading-relaxed m-0 bg-[#F8FAF9] p-3 rounded border border-[#D8E0DD]">
                  {prediction.explanation}
                </p>
              </div>

              {/* Confidence & Model Stats */}
              <div className="bg-[#EAEFEC] p-4 rounded-lg border border-[#D8E0DD] min-w-[220px] text-right space-y-1">
                <div className="text-[11px] font-mono uppercase text-[#4B5C59]">ML Model Confidence</div>
                <div className="text-[28px] font-bold font-mono text-[#093F3B]">
                  {prediction.confidence.toFixed(1)}%
                </div>
                <div className="text-[11px] font-mono text-[#2E7D4F] flex items-center justify-end gap-1">
                  <ShieldCheck size={12} /> Trust-Weighted 20-Feature
                </div>
                <div className="text-[10px] font-mono text-[#4B5C59] pt-1">
                  Synced: {lastUpdate.toLocaleTimeString()}
                </div>
              </div>

            </div>
          </div>

          {/* Grid: Recommended Actions & Upstream Influence */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
            
            {/* Left 1 Col: Recommended Operational Actions */}
            <div className="card">
              <h3 className="text-[16px] font-bold text-[#093F3B] mb-3 flex items-center gap-2">
                <AlertTriangle size={18} className="text-[#C98A2E]" />
                Recommended Operational Protocols
              </h3>
              <ul className="m-0 pl-0 list-none space-y-2.5">
                {prediction.recommended_actions.map((act, idx) => (
                  <li key={idx} className="flex items-start gap-2.5 text-[13px] text-[#101E1C] bg-[#F8FAF9] p-2.5 rounded border border-[#D8E0DD]/60">
                    <span className="flex items-center justify-center w-5 h-5 rounded-full bg-[#0E5C56] text-white text-[10px] font-mono shrink-0">
                      {idx + 1}
                    </span>
                    <span className="leading-snug">{act}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Right 2 Cols: Detailed Upstream River Basin Cascade Analysis */}
            <div className="lg:col-span-2 card">
              <div className="flex justify-between items-start mb-4 border-b border-[#D8E0DD] pb-3">
                <div>
                  <h3 className="text-[16px] font-bold text-[#093F3B] m-0 flex items-center gap-2">
                    <ArrowDownRight size={18} className="text-[#0E5C56]" />
                    Upstream River Basin Cascade Analysis
                  </h3>
                  <span className="text-[11px] font-mono text-[#4B5C59]">
                    {selectedDam.name} River System Topology
                  </span>
                </div>

                <div className="text-right font-mono text-xs">
                  <span className="text-[#0E5C56] font-bold bg-[#E3EEEC] px-2 py-0.5 rounded">
                    {prediction.upstream_info.upstream_dam_count} Upstream Dam(s) Registered
                  </span>
                </div>
              </div>

              {prediction.upstream_info.has_upstream ? (
                <div className="space-y-6">
                  
                  {/* Summary Bar */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
                    <div className="p-3 bg-[#F8FAF9] rounded border border-[#D8E0DD]">
                      <div className="text-[#4B5C59] text-[10px] uppercase">Combined Release</div>
                      <div className="text-[16px] font-bold text-[#093F3B]">
                        {prediction.upstream_info.total_upstream_release_cumecs !== null 
                          ? `${prediction.upstream_info.total_upstream_release_cumecs} m³/s` 
                          : 'Unavailable'}
                      </div>
                    </div>
                    <div className="p-3 bg-[#F8FAF9] rounded border border-[#D8E0DD]">
                      <div className="text-[#4B5C59] text-[10px] uppercase">Avg Upstream Storage</div>
                      <div className="text-[16px] font-bold text-[#093F3B]">
                        {prediction.upstream_info.avg_upstream_storage_percent !== null 
                          ? `${prediction.upstream_info.avg_upstream_storage_percent}%` 
                          : 'Unavailable'}
                      </div>
                    </div>
                    <div className="p-3 bg-[#F8FAF9] rounded border border-[#D8E0DD]">
                      <div className="text-[#4B5C59] text-[10px] uppercase">Cascade Pressure</div>
                      <div className="text-[16px] font-bold text-[#C9682A]">
                        {prediction.upstream_info.upstream_pressure_score} / 100
                      </div>
                    </div>
                    <div className="p-3 bg-[#F8FAF9] rounded border border-[#D8E0DD]">
                      <div className="text-[#4B5C59] text-[10px] uppercase">Est. Travel Time</div>
                      <div className="text-[16px] font-bold text-[#093F3B]">
                        {prediction.upstream_info.estimated_travel_time_hours !== null 
                          ? `~${prediction.upstream_info.estimated_travel_time_hours} hrs` 
                          : 'Unavailable'}
                      </div>
                    </div>
                  </div>

                  {/* Individual Upstream Contributor Dams List */}
                  <div>
                    <h4 className="text-[13px] font-bold text-[#0E5C56] uppercase tracking-wide mb-3 flex items-center gap-1.5 font-mono">
                      <Navigation size={14} />
                      Upstream Contributor Dam Stations
                    </h4>

                    {(prediction.upstream_info.contributors || []).length > 0 ? (
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        {(prediction.upstream_info.contributors || []).map((c, i) => (
                          <div key={i} className="p-3 bg-[#F8FAF9] rounded-lg border border-[#D8E0DD] text-xs font-mono space-y-1.5">
                            <div className="flex justify-between items-start">
                              <div>
                                <strong className="text-[13px] text-[#093F3B] font-display block">{c.name}</strong>
                                <span className="text-[10px] text-[#4B5C59]">{c.river} • {c.relationship_type}</span>
                              </div>
                              <span className={`px-1.5 py-0.5 rounded text-[10px] font-bold ${
                                c.data_status === 'FRESH' ? 'bg-[#E3EEEC] text-[#0E5C56]' : 'bg-[#FFF8E6] text-[#C99A1D]'
                              }`}>
                                {c.data_status}
                              </span>
                            </div>

                            <div className="pt-2 border-t border-[#D8E0DD]/60 grid grid-cols-2 gap-x-2 text-[11px]">
                              <div>
                                Release: <strong className="text-[#101E1C]">
                                  {c.release_cumecs !== null ? `${c.release_cumecs} m³/s` : 'Unavailable'}
                                </strong>
                              </div>
                              <div>
                                Distance: <strong className="text-[#101E1C]">{c.distance_km} km</strong>
                              </div>
                              <div>
                                Est. Travel: <strong className="text-[#101E1C]">
                                  {c.estimated_travel_time_hours !== null ? `~${c.estimated_travel_time_hours} hrs` : 'N/A'}
                                </strong>
                              </div>
                              <div>
                                Storage: <strong className="text-[#101E1C]">
                                  {c.storage_percent !== null ? `${c.storage_percent}%` : 'N/A'}
                                </strong>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="p-4 bg-[#F8FAF9] rounded text-center text-xs font-mono text-[#4B5C59] border border-dashed border-[#D8E0DD]">
                        No upstream reservoir observations available.
                      </div>
                    )}
                  </div>

                  {/* Flow Routing Velocity & Lead Time Summary */}
                  <div className="p-3 bg-[#EAEFEC] rounded-lg border border-[#D8E0DD] text-xs font-mono flex flex-wrap justify-between items-center gap-3">
                    <div className="flex items-center gap-2">
                      <Activity size={16} className="text-[#0E5C56]" />
                      <span>Flow Velocity: <strong className="text-[#093F3B]">{prediction.upstream_info.estimated_velocity_mps || '1.5'} m/s</strong></span>
                    </div>
                    <div>
                      <span>Max Distance: <strong className="text-[#093F3B]">{prediction.upstream_info.max_distance_km} km</strong></span>
                    </div>
                    <div>
                      <span>Warning Lead Time: <strong className="text-[#0E5C56]">~{prediction.upstream_info.estimated_lead_time_hours || prediction.upstream_info.estimated_travel_time_hours || 0} hrs</strong></span>
                    </div>
                  </div>

                </div>
              ) : (
                <div className="p-8 bg-[#F8FAF9] rounded border border-dashed border-[#D8E0DD] text-center text-xs font-mono text-[#4B5C59]">
                  Headwater station — No registered upstream cascade dams in river network.
                </div>
              )}
            </div>

          </div>

          {/* Real AGRISNET Station Telemetry & Feature Values */}
          <div className="card mb-12">
            <h3 className="text-[16px] font-bold text-[#093F3B] mb-4 flex items-center gap-2">
              <Layers size={18} className="text-[#0E5C56]" />
              Official AGRISNET Station Telemetry & Trust Weights
            </h3>

            <div className="overflow-x-auto">
              <table className="w-full text-left font-mono text-xs border-collapse">
                <thead>
                  <tr className="border-b-2 border-[#D8E0DD] text-[#4B5C59]">
                    <th className="pb-2">Parameter</th>
                    <th className="pb-2">Raw Portal Value</th>
                    <th className="pb-2">Trust Score</th>
                    <th className="pb-2">Trust-Weighted Value</th>
                    <th className="pb-2">Source Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#D8E0DD]/60">
                  <tr>
                    <td className="py-2.5 font-bold text-[#101E1C]">Storage Percentage</td>
                    <td>{selectedDam.storage_percent !== null ? `${selectedDam.storage_percent}%` : 'Data unavailable'}</td>
                    <td>{(selectedDam.trust_score * 100).toFixed(0)}%</td>
                    <td className="font-bold text-[#093F3B]">{prediction.feature_dict.storage_percent?.toFixed(1)}%</td>
                    <td>
                      <span className="bg-[#E3EEEC] text-[#0E5C56] px-2 py-0.5 rounded font-bold text-[10px]">
                        {selectedDam.data_status}
                      </span>
                    </td>
                  </tr>
                  <tr>
                    <td className="py-2.5 font-bold text-[#101E1C]">Inflow Rate</td>
                    <td>{selectedDam.inflow_cumecs !== null ? `${selectedDam.inflow_cumecs} m³/s` : 'Data unavailable'}</td>
                    <td>{(selectedDam.trust_score * 100).toFixed(0)}%</td>
                    <td className="font-bold text-[#093F3B]">{prediction.feature_dict.inflow_cumecs?.toFixed(1)} m³/s</td>
                    <td>
                      <span className="bg-[#E3EEEC] text-[#0E5C56] px-2 py-0.5 rounded font-bold text-[10px]">
                        {selectedDam.data_source}
                      </span>
                    </td>
                  </tr>
                  <tr>
                    <td className="py-2.5 font-bold text-[#101E1C]">Controlled Discharge</td>
                    <td>{selectedDam.outflow_cumecs !== null ? `${selectedDam.outflow_cumecs} m³/s` : 'Data unavailable'}</td>
                    <td>{(selectedDam.trust_score * 100).toFixed(0)}%</td>
                    <td className="font-bold text-[#093F3B]">{prediction.feature_dict.outflow_cumecs?.toFixed(1)} m³/s</td>
                    <td>
                      <span className="bg-[#E3EEEC] text-[#0E5C56] px-2 py-0.5 rounded font-bold text-[10px]">
                        {selectedDam.data_status}
                      </span>
                    </td>
                  </tr>
                  <tr>
                    <td className="py-2.5 font-bold text-[#101E1C]">Water Level</td>
                    <td>{selectedDam.level_m !== null ? `${selectedDam.level_m} m` : 'Data unavailable'}</td>
                    <td>{(selectedDam.trust_score * 100).toFixed(0)}%</td>
                    <td className="font-bold text-[#093F3B]">{selectedDam.level_m !== null ? `${selectedDam.level_m} m` : 'Data unavailable'}</td>
                    <td>
                      <span className="bg-[#E3EEEC] text-[#0E5C56] px-2 py-0.5 rounded font-bold text-[10px]">
                        {selectedDam.data_status}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          {/* SEPARATE DEMO & FAULT INJECTION CONTROLS SECTION */}
          <div className="mt-12 pt-8 border-t border-[#D8E0DD]">
            <div className="mb-4">
              <span className="eyebrow text-[#C9682A]">Interactive Demo & Fault Injection Laboratory</span>
              <h3 className="text-[20px] font-display text-[#093F3B] m-0">Trust Engine Sensor Anomaly Simulator</h3>
              <p className="text-xs text-[#4B5C59] mt-1">
                Inject artificial sensor glitches, zero-drifts, or flood events into the synthetic telemetry stream to observe active Trust Score degradation.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
              {demoSensors.map((s) => (
                <TrustCard key={`demo-trust-${s.sensor_id}`} data={s} />
              ))}
            </div>

            <DemoControls onReset={handleResetDemo} />
          </div>

        </>
      )}

    </div>
  );
};

export default PredictPage;
