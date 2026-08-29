import React, { useState } from 'react';
import axios from 'axios';
import { Play, AlertOctagon, RotateCcw, Siren } from 'lucide-react';

interface DemoControlsProps {
  onReset: () => void;
}

const DemoControls: React.FC<DemoControlsProps> = ({ onReset }) => {
  const [status, setStatus] = useState("Idle");

  const injectFault = async () => {
    setStatus("Injecting fault...");
    try {
      await axios.post('/api/v1/sensors/ingest', {
        sensor_id: "res_lvl_1",
        raw_value: 800.0,
      });
      setStatus("Fault injected: res_lvl_1 spike");
    } catch (e) {
      setStatus("Failed to inject fault");
    }
  };

  const triggerFlood = async () => {
    setStatus("Triggering severe flood...");
    try {
      await axios.post('/api/v1/sensors/ingest', { sensor_id: "rain_1", raw_value: 120.0 });
      await axios.post('/api/v1/sensors/ingest', { sensor_id: "inflow_1", raw_value: 2000.0 });
      await axios.post('/api/v1/sensors/ingest', { sensor_id: "res_lvl_1", raw_value: 26.0 });
      await axios.post('/api/v1/sensors/ingest', { sensor_id: "dam_flow_1", raw_value: 2500.0 });
      setStatus("Severe flood triggered");
    } catch (e) {
      setStatus("Failed to trigger flood");
    }
  };

  return (
    <div className="card mt-8">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-xl font-display text-tn-primaryDark m-0">Demo Overrides</h2>
        <span className="text-xs font-mono text-tn-accent bg-tn-accentTint px-3 py-1 rounded-full">{status}</span>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <button onClick={onReset} className="btn btn-ghost">
          <RotateCcw size={16} /> Reset Baseline
        </button>
        
        <button 
          onClick={() => {
            const num = Math.random() * 5 + 15;
            axios.post('/api/v1/sensors/ingest', { sensor_id: "res_lvl_1", raw_value: num });
            setStatus("Sent normal tick");
          }}
          className="btn btn-ghost border-tn-primary/20 text-tn-primary hover:bg-tn-primaryTint"
        >
          <Play size={16} /> Normal Tick
        </button>
        
        <button onClick={injectFault} className="btn btn-ghost border-tn-accent/30 text-tn-accent hover:bg-tn-accentTint">
          <AlertOctagon size={16} /> Break Sensor
        </button>
        
        <button onClick={triggerFlood} className="btn btn-primary bg-tn-riskSevere hover:bg-[#8A1D1A]">
          <Siren size={16} /> Trigger Real Flood
        </button>
      </div>
    </div>
  );
};

export default DemoControls;