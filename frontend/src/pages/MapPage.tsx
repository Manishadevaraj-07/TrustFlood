import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { MapContainer, TileLayer, CircleMarker, Popup, Tooltip, useMap } from 'react-leaflet';
import L from 'leaflet';
import { DamObservation, fetchDams } from '../services/api';
import { Navigation, Maximize2, Database } from 'lucide-react';
import 'leaflet/dist/leaflet.css';

// Helper component to adjust map bounds to fit all dams
const FitBoundsHandler: React.FC<{ dams: DamObservation[]; triggerFit: number }> = ({ dams, triggerFit }) => {
  const map = useMap();

  useEffect(() => {
    if (dams.length > 0) {
      const validCoords = dams.filter(d => d.latitude && d.longitude).map(d => [d.latitude, d.longitude] as [number, number]);
      if (validCoords.length > 0) {
        const bounds = L.latLngBounds(validCoords);
        map.fitBounds(bounds, { padding: [40, 40] });
      }
    }
  }, [dams, triggerFit, map]);

  return null;
};

// Helper component to center map on selected dam
const CenterMapHandler: React.FC<{ targetDam: DamObservation | null }> = ({ targetDam }) => {
  const map = useMap();

  useEffect(() => {
    if (targetDam && targetDam.latitude && targetDam.longitude) {
      map.setView([targetDam.latitude, targetDam.longitude], 10, { animate: true });
    }
  }, [targetDam, map]);

  return null;
};

const MapPage: React.FC = () => {
  const [dams, setDams] = useState<DamObservation[]>([]);
  const [selectedDam, setSelectedDam] = useState<DamObservation | null>(null);
  const [triggerFit, setTriggerFit] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);
  const navigate = useNavigate();

  const loadData = async () => {
    try {
      const damList = await fetchDams();
      setDams(damList);
    } catch (e) {
      console.error("Failed to load map dam data", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const getMarkerColor = (dam: DamObservation) => {
    if (dam.data_status === 'UNAVAILABLE' || dam.storage_percent === null) {
      return '#6B7280'; // Gray for unavailable
    }
    const stg = dam.storage_percent;
    if (stg > 85) return '#A82420'; // Red for critical
    if (stg > 70) return '#C9682A'; // Orange for warning
    return '#2E7D4F'; // Green for normal
  };

  const getRiskStatusLabel = (dam: DamObservation) => {
    if (dam.data_status === 'UNAVAILABLE' || dam.storage_percent === null) {
      return 'DATA UNAVAILABLE';
    }
    const stg = dam.storage_percent;
    if (stg > 85) return 'CRITICAL';
    if (stg > 70) return 'WARNING';
    return 'NORMAL';
  };

  return (
    <div className="max-w-[1180px] mx-auto w-full px-6 py-6 pb-16 flex flex-col min-h-[calc(100vh-64px)]">
      
      {/* Header */}
      <div className="mb-4 flex flex-col sm:flex-row justify-between items-start sm:items-end gap-3">
        <div>
          <div className="eyebrow">Real-time AGRISNET reservoir observations • {dams.length} monitored dams</div>
          <h1 className="text-[28px] font-display text-[#093F3B] m-0">Tamil Nadu Dam Monitoring Network</h1>
        </div>

        <div className="flex items-center gap-3">
          <div className="bg-white px-3 py-1.5 rounded-lg border border-[#D8E0DD] text-xs font-mono flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
            <span className="font-bold text-[#093F3B]">{dams.length} Active Dam Stations</span>
          </div>
          <button 
            onClick={() => setTriggerFit(prev => prev + 1)}
            className="btn btn-sm bg-[#0E5C56] text-white hover:bg-[#093F3B] flex items-center gap-1.5 font-mono text-xs"
          >
            <Maximize2 size={13} />
            Fit All Dams
          </button>
        </div>
      </div>

      {/* Legend & Filter Bar */}
      <div className="card p-3 mb-4 bg-white border border-[#D8E0DD] flex flex-wrap items-center justify-between gap-4 text-xs font-mono">
        <div className="flex items-center gap-4 flex-wrap">
          <span className="font-bold text-[#093F3B] uppercase text-[11px]">Dam Status Legend:</span>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-[#2E7D4F]"></span>
            <span>NORMAL</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-[#C9682A]"></span>
            <span>WARNING (&gt;70%)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-[#A82420]"></span>
            <span>CRITICAL (&gt;85%)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-[#6B7280]"></span>
            <span>DATA UNAVAILABLE</span>
          </div>
        </div>

        <div className="text-[11px] text-[#4B5C59] flex items-center gap-1">
          <Database size={13} className="text-[#0E5C56]" /> Source: Official TN AGRISNET
        </div>
      </div>

      {/* Map & Station List Container */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 flex-1">
        
        {/* Map View (3 cols) */}
        <div className="lg:col-span-3 card p-0 overflow-hidden relative min-h-[500px] border border-[#D8E0DD] z-0">
          {loading ? (
            <div className="p-12 text-center text-[#4B5C59] font-mono text-xs">Loading dam locations...</div>
          ) : (
            <MapContainer 
              center={[11.1271, 78.6569]} 
              zoom={7} 
              style={{ height: '100%', width: '100%', minHeight: '520px', backgroundColor: '#EAEFEC' }}
            >
              {/* Working Public OpenStreetMap Tile Layer (No API key required) */}
              <TileLayer
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              />

              <FitBoundsHandler dams={dams} triggerFit={triggerFit} />
              <CenterMapHandler targetDam={selectedDam} />

              {/* Render All 20 Dam Markers */}
              {dams.map((dam) => {
                const color = getMarkerColor(dam);
                const statusLabel = getRiskStatusLabel(dam);

                return (
                  <CircleMarker 
                    key={dam.dam_id} 
                    center={[dam.latitude, dam.longitude]} 
                    radius={11} 
                    pathOptions={{ color: '#093F3B', weight: 1.5, fillColor: color, fillOpacity: 0.9 }}
                    eventHandlers={{
                      click: () => setSelectedDam(dam)
                    }}
                  >
                    {/* Clean Permanent Name Tooltip */}
                    <Tooltip direction="top" offset={[0, -10]} opacity={0.9} permanent className="font-mono text-[10px] font-bold">
                      {dam.name}
                    </Tooltip>

                    {/* Rich Interactive Popup */}
                    <Popup className="font-sans">
                      <div className="p-1 min-w-[220px]">
                        <div className="flex justify-between items-start mb-1">
                          <span className="text-[10px] font-mono uppercase text-[#4B5C59]">
                            {dam.district} • {dam.river_basin} Basin
                          </span>
                          <span className={`px-1.5 py-0.5 rounded text-[9px] font-mono font-bold text-white ${
                            statusLabel === 'NORMAL' ? 'bg-[#2E7D4F]' :
                            statusLabel === 'WARNING' ? 'bg-[#C9682A]' :
                            statusLabel === 'CRITICAL' ? 'bg-[#A82420]' : 'bg-[#6B7280]'
                          }`}>
                            {statusLabel}
                          </span>
                        </div>

                        <strong className="block text-base text-[#093F3B] font-display mb-2">{dam.name}</strong>
                        
                        <div className="space-y-1 font-mono text-xs text-[#101E1C] bg-[#F8FAF9] p-2.5 rounded border border-[#D8E0DD] mb-2">
                          <div className="flex justify-between">
                            <span>Storage Pct:</span>
                            <strong className="text-[#093F3B]">
                              {dam.storage_percent !== null ? `${dam.storage_percent}%` : 'Unavailable'}
                            </strong>
                          </div>
                          <div className="flex justify-between">
                            <span>Storage Vol:</span>
                            <strong>{dam.storage_mcm !== null ? `${dam.storage_mcm} MCM` : 'Unavailable'}</strong>
                          </div>
                          <div className="flex justify-between">
                            <span>Water Level:</span>
                            <strong>{dam.level_m !== null ? `${dam.level_m} m` : 'Unavailable'}</strong>
                          </div>
                          <div className="flex justify-between">
                            <span>Inflow:</span>
                            <strong>{dam.inflow_cumecs !== null ? `${dam.inflow_cumecs} m³/s` : 'Unavailable'}</strong>
                          </div>
                          <div className="flex justify-between">
                            <span>Release:</span>
                            <strong>{dam.outflow_cumecs !== null ? `${dam.outflow_cumecs} m³/s` : 'Unavailable'}</strong>
                          </div>
                        </div>

                        <div className="flex justify-between items-center text-[10px] font-mono pt-1">
                          <span className={`px-1.5 py-0.5 rounded font-bold ${
                            dam.data_status === 'FRESH' ? 'bg-[#E3EEEC] text-[#0E5C56]' : 'bg-[#FFF8E6] text-[#C99A1D]'
                          }`}>
                            {dam.data_status}
                          </span>
                          <button 
                            onClick={() => navigate(`/predict?dam=${dam.dam_id}`)}
                            className="text-[#C98A2E] font-bold underline hover:text-[#093F3B]"
                          >
                            Inspect Telemetry & ML →
                          </button>
                        </div>
                      </div>
                    </Popup>
                  </CircleMarker>
                );
              })}

            </MapContainer>
          )}
        </div>

        {/* 20 Dam Stations Interactive Panel (1 col) */}
        <div className="card p-4 bg-white border border-[#D8E0DD] max-h-[560px] flex flex-col">
          <div className="mb-3 border-b border-[#D8E0DD] pb-2">
            <h3 className="text-[14px] font-bold text-[#093F3B] m-0 font-display flex items-center gap-1.5">
              <Navigation size={14} className="text-[#0E5C56]" />
              20 Dam Stations Panel
            </h3>
            <span className="text-[10px] text-[#4B5C59] font-mono">Click station to locate on map</span>
          </div>

          <div className="overflow-y-auto space-y-2 pr-1 flex-1 font-mono text-xs divide-y divide-[#D8E0DD]/40">
            {dams.map((dam) => {
              const statusLabel = getRiskStatusLabel(dam);
              const color = getMarkerColor(dam);
              const isSelected = selectedDam?.dam_id === dam.dam_id;

              return (
                <div 
                  key={dam.dam_id}
                  onClick={() => setSelectedDam(dam)}
                  className={`pt-2 cursor-pointer transition-colors p-2 rounded hover:bg-[#F8FAF9] ${
                    isSelected ? 'bg-[#EAEFEC] border-l-2 border-l-[#0E5C56]' : ''
                  }`}
                >
                  <div className="flex justify-between items-start mb-0.5">
                    <span className="font-bold text-[#093F3B] text-[12px]">{dam.name}</span>
                    <span 
                      className="w-2.5 h-2.5 rounded-full shrink-0 mt-1" 
                      style={{ backgroundColor: color }}
                      title={statusLabel}
                    ></span>
                  </div>
                  <div className="flex justify-between items-center text-[10px] text-[#4B5C59]">
                    <span>{dam.district}</span>
                    <span className="font-semibold text-[#101E1C]">
                      {dam.storage_percent !== null ? `${dam.storage_percent}%` : 'Unavailable'}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

      </div>

    </div>
  );
};

export default MapPage;
