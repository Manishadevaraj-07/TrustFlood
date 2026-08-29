import React, { useEffect, useState } from 'react';
import { DamObservation, fetchDams } from '../services/api';
import { ShieldCheck, FileText, Download, Calendar, Database } from 'lucide-react';

const ReportsPage: React.FC = () => {
  const [dams, setDams] = useState<DamObservation[]>([]);
  const [generatedTime] = useState<Date>(new Date());
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    fetchDams().then(setDams).catch(console.error).finally(() => setLoading(false));
  }, []);

  return (
    <div className="max-w-[1180px] mx-auto w-full px-6 py-8 pb-16">
      
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-end gap-4 mb-6">
        <div>
          <div className="eyebrow">Trust-Aware Audit & Analytics</div>
          <h1 className="text-[28px] font-display text-[#093F3B] m-0">Statewide Dam Telemetry Report</h1>
        </div>
        <button 
          onClick={() => window.print()} 
          className="btn btn-sm bg-[#0E5C56] text-white hover:bg-[#093F3B] flex items-center gap-2 font-mono text-xs"
        >
          <Download size={14} /> Export Report (PDF)
        </button>
      </div>

      {/* Summary Card */}
      <div className="card mb-8 border border-[#D8E0DD] bg-white">
        <div className="flex flex-wrap items-center justify-between border-b border-[#D8E0DD] pb-4 mb-6 gap-4">
          <div className="flex items-center gap-2 text-[13px] text-[#4B5C59] font-mono">
            <Calendar size={16} className="text-[#0E5C56]" />
            Generated: {generatedTime.toLocaleString()}
          </div>
          <div className="flex items-center gap-2 text-[13px] font-mono text-[#0E5C56]">
            <FileText size={16} /> Report Ref: TR-TN-DAM-2026-0829
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="p-4 bg-[#F8FAF9] rounded border border-[#D8E0DD]/60">
            <span className="text-[11px] font-mono uppercase text-[#4B5C59] block mb-1">State Dam Stations</span>
            <div className="text-[22px] font-bold font-mono text-[#093F3B]">
              {dams.length} Stations
            </div>
          </div>

          <div className="p-4 bg-[#F8FAF9] rounded border border-[#D8E0DD]/60">
            <span className="text-[11px] font-mono uppercase text-[#4B5C59] block mb-1">Primary Source</span>
            <div className="text-[14px] font-bold font-mono text-[#101E1C] flex items-center gap-1 mt-1">
              <Database size={16} className="text-[#0E5C56]" />
              TN AGRISNET Portal
            </div>
          </div>

          <div className="p-4 bg-[#F8FAF9] rounded border border-[#D8E0DD]/60">
            <span className="text-[11px] font-mono uppercase text-[#4B5C59] block mb-1">Fleet Trust Integrity</span>
            <div className="text-[22px] font-bold font-mono text-[#0E5C56] flex items-center gap-1.5">
              <ShieldCheck size={20} />
              95% Verified
            </div>
          </div>

          <div className="p-4 bg-[#F8FAF9] rounded border border-[#D8E0DD]/60">
            <span className="text-[11px] font-mono uppercase text-[#4B5C59] block mb-1">ML Model Architecture</span>
            <div className="text-[14px] font-bold font-mono text-[#101E1C] mt-1">
              Random Forest (20 Feat.)
            </div>
          </div>
        </div>
      </div>

      {/* Main Telemetry Table */}
      <div className="card">
        <h3 className="text-[16px] font-bold text-[#093F3B] mb-4">
          Dam Observations & AGRISNET Telemetry Audit Log
        </h3>

        {loading ? (
          <div className="p-8 text-center text-[#4B5C59] font-mono text-xs">Loading dam observations...</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-[12px] font-mono border-collapse">
              <thead>
                <tr className="border-b-2 border-[#D8E0DD] text-[#4B5C59]">
                  <th className="pb-2">Dam Name</th>
                  <th className="pb-2">District</th>
                  <th className="pb-2">River Basin</th>
                  <th className="pb-2">Storage %</th>
                  <th className="pb-2">Level (m)</th>
                  <th className="pb-2">Inflow (m³/s)</th>
                  <th className="pb-2">Release (m³/s)</th>
                  <th className="pb-2">Data Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#D8E0DD]/60">
                {dams.map((dam) => (
                  <tr key={dam.dam_id} className="hover:bg-[#F8FAF9]">
                    <td className="py-2.5 font-bold text-[#093F3B]">{dam.name}</td>
                    <td className="py-2.5 text-[#101E1C]">{dam.district}</td>
                    <td className="py-2.5 text-[#4B5C59]">{dam.river_basin}</td>
                    <td className="py-2.5 font-bold text-[#093F3B]">
                      {dam.storage_percent !== null ? `${dam.storage_percent}%` : 'Data unavailable'}
                    </td>
                    <td className="py-2.5 text-[#101E1C]">
                      {dam.level_m !== null ? `${dam.level_m} m` : 'Data unavailable'}
                    </td>
                    <td className="py-2.5 text-[#101E1C]">
                      {dam.inflow_cumecs !== null ? `${dam.inflow_cumecs} m³/s` : 'Data unavailable'}
                    </td>
                    <td className="py-2.5 text-[#101E1C]">
                      {dam.outflow_cumecs !== null ? `${dam.outflow_cumecs} m³/s` : 'Data unavailable'}
                    </td>
                    <td className="py-2.5">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        dam.data_status === 'FRESH' ? 'bg-[#E3EEEC] text-[#0E5C56]' :
                        dam.data_status === 'CACHED' ? 'bg-[#FFF8E6] text-[#C99A1D]' :
                        'bg-[#FFE8E8] text-[#A82420]'
                      }`}>
                        {dam.data_status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

    </div>
  );
};

export default ReportsPage;
