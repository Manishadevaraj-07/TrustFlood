import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { DamObservation, fetchDams, refreshDams } from '../services/api';
import StorageGauge from '../components/StorageGauge';
import { RefreshCw, Database, ShieldCheck, MapPin } from 'lucide-react';

const DashboardOverview: React.FC = () => {
  const [dams, setDams] = useState<DamObservation[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [refreshing, setRefreshing] = useState<boolean>(false);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());
  const navigate = useNavigate();

  const loadData = async () => {
    try {
      const data = await fetchDams();
      setDams(data);
      setLastUpdate(new Date());
    } catch (e) {
      console.error("Failed to load dam data from API", e);
    } finally {
      setLoading(false);
    }
  };

  const handleManualRefresh = async () => {
    setRefreshing(true);
    try {
      await refreshDams();
      await loadData();
    } catch (e) {
      console.error("Failed to refresh dams", e);
    } finally {
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="max-w-[1180px] mx-auto w-full px-6 py-8 pb-16">
      
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-end gap-4 mb-6">
        <div>
          <div className="eyebrow">Tamil Nadu WRD • Live Monitoring Network</div>
          <h1 className="text-[28px] font-display m-0 text-[#093F3B]">Tamil Nadu Dam Flood Intelligence</h1>
        </div>
        <div className="flex items-center gap-3">
          <button 
            onClick={handleManualRefresh}
            disabled={refreshing}
            className="btn btn-sm bg-[#0E5C56] text-white hover:bg-[#093F3B] flex items-center gap-2 font-mono text-xs"
          >
            <RefreshCw size={14} className={refreshing ? "animate-spin" : ""} />
            {refreshing ? "Fetching Portal..." : "Fetch Portal Data"}
          </button>
          <Link to="/map" className="btn btn-ghost btn-sm border-[#D8E0DD] text-[#093F3B]">
            Open Full Map →
          </Link>
        </div>
      </div>

      {/* Network Overview Summary Banner */}
      <div className="card mb-8 bg-white border border-[#D8E0DD] p-5">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 divide-y md:divide-y-0 md:divide-x divide-[#D8E0DD]">
          <div className="pr-4">
            <span className="text-[11px] font-mono text-[#4B5C59] uppercase block mb-1">Monitored Dams</span>
            <span className="text-[22px] font-bold font-mono text-[#093F3B]">{dams.length} Major Dams</span>
          </div>
          <div className="pt-2 md:pt-0 md:px-4">
            <span className="text-[11px] font-mono text-[#4B5C59] uppercase block mb-1">Primary Source</span>
            <span className="text-[13px] font-semibold text-[#101E1C] flex items-center gap-1 mt-1">
              <Database size={14} className="text-[#0E5C56]" />
              TN AGRISNET Portal
            </span>
          </div>
          <div className="pt-2 md:pt-0 md:px-4">
            <span className="text-[11px] font-mono text-[#4B5C59] uppercase block mb-1">Trust Engine</span>
            <span className="text-[13px] font-semibold text-[#2E7D4F] flex items-center gap-1 mt-1">
              <ShieldCheck size={14} />
              Active Dynamic Weighting
            </span>
          </div>
          <div className="pt-2 md:pt-0 md:pl-4">
            <span className="text-[11px] font-mono text-[#4B5C59] uppercase block mb-1">Last Synced</span>
            <span className="text-[13px] font-mono text-[#101E1C] block mt-1">
              {lastUpdate.toLocaleTimeString()}
            </span>
          </div>
        </div>
      </div>

      <h2 className="text-[20px] mb-4 text-[#093F3B] font-display">Active State Dam Stations</h2>

      {/* Dam Cards Grid */}
      {loading ? (
        <div className="p-12 text-center text-[#4B5C59] font-mono">Loading real reservoir telemetry...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {dams.map((dam) => {
            const stgPct = dam.storage_percent !== null ? dam.storage_percent : 0;
            const hasData = dam.data_status !== 'UNAVAILABLE' && dam.storage_percent !== null;

            return (
              <div 
                key={dam.dam_id} 
                onClick={() => navigate(`/predict?dam=${dam.dam_id}`)}
                className="card block cursor-pointer hover:border-[#C98A2E] transition-all bg-white"
              >
                {/* Card Top */}
                <div className="flex justify-between items-start mb-3">
                  <div>
                    <div className="eyebrow flex items-center gap-1">
                      <MapPin size={12} /> {dam.district} • {dam.river_basin} Basin
                    </div>
                    <h3 className="m-0 text-lg font-display text-[#093F3B]">{dam.name}</h3>
                  </div>
                  
                  {/* Freshness Badge */}
                  <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold ${
                    dam.data_status === 'FRESH' ? 'bg-[#E3EEEC] text-[#0E5C56]' :
                    dam.data_status === 'CACHED' ? 'bg-[#FFF8E6] text-[#C99A1D]' :
                    'bg-[#FFE8E8] text-[#A82420]'
                  }`}>
                    {dam.data_status}
                  </span>
                </div>

                {/* Storage Gauge */}
                {hasData ? (
                  <StorageGauge percent={stgPct} riskLevel={stgPct > 85 ? 'WARNING' : stgPct > 70 ? 'WATCH' : 'NORMAL'} size="md" />
                ) : (
                  <div className="my-6 p-4 bg-[#F8FAF9] rounded text-center border border-dashed border-[#D8E0DD] text-[12px] font-mono text-[#4B5C59]">
                    Data unavailable from AGRISNET
                  </div>
                )}

                {/* Live Telemetry Grid */}
                <div className="mt-4 pt-3 border-t border-[#D8E0DD]/60 text-xs">
                  <div className="font-semibold text-[#0E5C56] flex justify-between items-center mb-1">
                    <span className="text-[10px] uppercase font-mono">AGRISNET TELEMETRY</span>
                    <span className="text-[10px] text-[#4B5C59] font-mono">
                      Cap: {dam.capacity_mcm} MCM
                    </span>
                  </div>

                  <div className="grid grid-cols-2 gap-x-2 gap-y-1 text-[#4B5C59] text-[11px] font-mono mt-2">
                    <div>
                      Inflow: <strong className="text-[#101E1C]">
                        {dam.inflow_cumecs !== null ? `${dam.inflow_cumecs.toFixed(0)} m³/s` : 'Data unavailable'}
                      </strong>
                    </div>
                    <div>
                      Release: <strong className="text-[#101E1C]">
                        {dam.outflow_cumecs !== null ? `${dam.outflow_cumecs.toFixed(0)} m³/s` : 'Data unavailable'}
                      </strong>
                    </div>
                    <div>
                      Level: <strong className="text-[#101E1C]">
                        {dam.level_m !== null ? `${dam.level_m.toFixed(2)} m` : 'Data unavailable'}
                      </strong>
                    </div>
                    <div>
                      Storage: <strong className="text-[#101E1C]">
                        {dam.storage_mcm !== null ? `${dam.storage_mcm.toFixed(1)} MCM` : 'Data unavailable'}
                      </strong>
                    </div>
                  </div>
                </div>

                <div className="mt-3 pt-2 text-[11px] text-[#C98A2E] font-medium flex justify-between items-center border-t border-[#D8E0DD]/30">
                  <span>View Trust & ML Predict →</span>
                  <span className="text-[10px] text-[#4B5C59] font-mono">Src: {dam.data_source}</span>
                </div>
              </div>
            );
          })}
        </div>
      )}

    </div>
  );
};

export default DashboardOverview;
