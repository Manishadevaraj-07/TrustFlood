import axios from 'axios';

const API_BASE = '/api/v1';

export interface SensorStatus {
  sensor: string;
  sensor_id: string;
  type: string;
  raw_value: number;
  feature_value: number;
  trust_score: number;
  status: string;
  explanation: string;
  history: { timestamp: string, raw: number, feature: number, trust: number }[];
}

export interface PredictionResult {
  timestamp: string;
  risk_level: string;
  confidence: number;
  explanation: string;
  active_alerts: string[];
}

export interface DamObservation {
  dam_id: string;
  name: string;
  district: string;
  river_basin: string;
  latitude: number;
  longitude: number;
  capacity_mcm: number;
  full_depth_ft: number;
  storage_mcm: number | null;
  storage_percent: number | null;
  storage_trend: number;
  level_m: number | null;
  inflow_cumecs: number | null;
  outflow_cumecs: number | null;
  rainfall_mm: number | null;
  data_source: string;
  data_status: 'FRESH' | 'CACHED' | 'UNAVAILABLE';
  fetched_at: string;
  trust_score: number;
  trust_status: string;
}

export interface UpstreamContributor {
  dam_id: string;
  name: string;
  river: string;
  relationship_type: string;
  release_cumecs: number | null;
  inflow_cumecs: number | null;
  storage_percent: number | null;
  distance_km: number;
  data_status: 'FRESH' | 'CACHED' | 'UNAVAILABLE';
  estimated_velocity_mps: number | null;
  estimated_travel_time_hours: number | null;
}

export interface DamPrediction {
  dam_id: string;
  dam_name: string;
  risk_level: string;
  flood_risk_raw: string;
  confidence: number;
  probabilities: Record<string, number>;
  explanation: string;
  recommended_actions: string[];
  upstream_info: {
    has_upstream: boolean;
    upstream_dam_count: number;
    available_source_count: number;
    missing_source_count: number;
    total_upstream_release_cumecs: number | null;
    avg_upstream_storage_percent: number | null;
    max_distance_km: number;
    estimated_velocity_mps: number | null;
    estimated_travel_time_hours: number | null;
    hours_until_upstream_arrival: number | null;
    estimated_lead_time_hours: number | null;
    upstream_pressure_score: number;
    contributors: UpstreamContributor[];
    // Legacy ML vector keys
    upstream_release_cumecs: number;
    upstream_inflow_cumecs: number;
    upstream_storage_percent: number;
    upstream_distance_km: number;
  };
  feature_dict: Record<string, any>;
}

export interface HealthReadyResponse {
  status: string;
  data_freshness: 'FRESH' | 'CACHED' | 'DEGRADED' | 'UNAVAILABLE';
  checks: Record<string, string>;
  monitored_dams_count: number;
  timestamp: string;
}

export const fetchStatus = async (): Promise<SensorStatus[]> => {
  const res = await axios.get(`${API_BASE}/status`);
  return res.data.sensors;
};

export const fetchPrediction = async (): Promise<PredictionResult> => {
  const res = await axios.get(`${API_BASE}/prediction`);
  return res.data;
};

export const resetSensors = async () => {
  await axios.post(`${API_BASE}/sensors/reset`);
};

export const fetchDams = async (): Promise<DamObservation[]> => {
  const res = await axios.get(`${API_BASE}/dams`);
  return res.data.dams;
};

export const fetchDamDetails = async (damId: string): Promise<DamObservation> => {
  const res = await axios.get(`${API_BASE}/dams/${damId}`);
  return res.data;
};

export const fetchDamPrediction = async (damId: string): Promise<DamPrediction> => {
  const res = await axios.get(`${API_BASE}/dams/${damId}/prediction`);
  return res.data;
};

export const refreshDams = async (): Promise<void> => {
  await axios.post(`${API_BASE}/dams/refresh`);
};

export const fetchHealthReady = async (): Promise<HealthReadyResponse> => {
  const res = await axios.get(`${API_BASE}/health/ready`);
  return res.data;
};
