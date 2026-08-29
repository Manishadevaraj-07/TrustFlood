import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import TrustFloodSensorCard from '../components/TrustFloodSensorCard';
import { SensorStatus } from '../services/api';

describe('TrustFloodSensorCard Logic', () => {
  it('renders normal trusted sensor correctly', () => {
    const data: SensorStatus = {
      sensor: 'res_lvl_1',
      sensor_id: 's1',
      type: 'water_level',
      raw_value: 15.5,
      feature_value: 15.5,
      trust_score: 100,
      status: 'VALID',
      explanation: 'OK',
      history: []
    };
    
    render(<TrustFloodSensorCard data={data} />);
    
    expect(screen.getByText('res_lvl_1')).toBeDefined();
    expect(screen.getByText('100/100 Trusted')).toBeDefined();
    expect(screen.getByText('ACTIVE (TRUSTED)')).toBeDefined();
    expect(screen.queryByText('Reading ignored by ML model')).toBeNull();
  });

  it('renders critical faulty sensor with dampening warning', () => {
    const data: SensorStatus = {
      sensor: 'res_lvl_1',
      sensor_id: 's1',
      type: 'water_level',
      raw_value: 500.0,
      feature_value: 15.0,
      trust_score: 10,
      status: 'CRITICAL_FAULT',
      explanation: 'Sensor declared faulty.',
      history: []
    };
    
    render(<TrustFloodSensorCard data={data} />);
    
    expect(screen.getByText('10/100 Untrusted')).toBeDefined();
    expect(screen.getByText('DAMPED (IGNORED)')).toBeDefined();
    expect(screen.getByText(/Reading ignored by ML model/)).toBeDefined();
  });
});
