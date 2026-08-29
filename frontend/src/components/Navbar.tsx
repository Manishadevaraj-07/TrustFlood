import React, { useEffect, useState } from 'react';
import { NavLink, Link } from 'react-router-dom';
import { fetchHealthReady } from '../services/api';

const Navbar: React.FC = () => {
  const [freshness, setFreshness] = useState<'FRESH' | 'CACHED' | 'DEGRADED' | 'UNAVAILABLE'>('FRESH');

  useEffect(() => {
    const checkHealth = () => {
      fetchHealthReady()
        .then(res => {
          setFreshness(res.data_freshness || 'FRESH');
        })
        .catch(() => {
          setFreshness('UNAVAILABLE');
        });
    };

    checkHealth();
    const interval = setInterval(checkHealth, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="bg-white border-b border-[#D8E0DD] sticky top-0 z-50">
      <div className="max-w-[1180px] mx-auto px-6 h-16 flex items-center justify-between">
        
        <Link to="/" className="flex items-center gap-3 font-serif text-[20px] font-semibold text-[#093F3B] no-underline">
          <span className="flex items-center justify-center w-[30px] h-[30px] rounded-full bg-[#0E5C56] text-white text-[15px] font-mono tracking-tighter">TN</span>
          TrustFlood Watch
        </Link>

        <nav className="hidden md:flex items-center gap-6 text-[14px] font-sans">
          <NavLink 
            to="/" 
            className={({isActive}) => `pb-1 border-b-2 transition-colors ${isActive ? 'border-[#C98A2E] text-[#093F3B] font-semibold' : 'border-transparent text-[#4B5C59] hover:text-[#093F3B]'}`}
          >
            Dashboard
          </NavLink>
          <NavLink 
            to="/map" 
            className={({isActive}) => `pb-1 border-b-2 transition-colors ${isActive ? 'border-[#C98A2E] text-[#093F3B] font-semibold' : 'border-transparent text-[#4B5C59] hover:text-[#093F3B]'}`}
          >
            Map
          </NavLink>
          <NavLink 
            to="/predict" 
            className={({isActive}) => `pb-1 border-b-2 transition-colors ${isActive ? 'border-[#C98A2E] text-[#093F3B] font-semibold' : 'border-transparent text-[#4B5C59] hover:text-[#093F3B]'}`}
          >
            Predict
          </NavLink>
          <NavLink 
            to="/alerts" 
            className={({isActive}) => `pb-1 border-b-2 transition-colors ${isActive ? 'border-[#C98A2E] text-[#093F3B] font-semibold' : 'border-transparent text-[#4B5C59] hover:text-[#093F3B]'}`}
          >
            Alerts
          </NavLink>
          <NavLink 
            to="/reports" 
            className={({isActive}) => `pb-1 border-b-2 transition-colors ${isActive ? 'border-[#C98A2E] text-[#093F3B] font-semibold' : 'border-transparent text-[#4B5C59] hover:text-[#093F3B]'}`}
          >
            Reports
          </NavLink>
        </nav>

        <div className="flex items-center gap-3 text-[13px] text-[#4B5C59]">
          <div className="flex items-center gap-1.5 bg-[#EAEFEC] px-2 py-1 rounded font-mono">
            <div className={`w-2 h-2 rounded-full ${
              freshness === 'FRESH' ? 'bg-green-500 animate-pulse' :
              freshness === 'CACHED' ? 'bg-amber-500' : 'bg-red-500'
            }`}></div>
            <span className="font-bold text-[11px] text-[#093F3B]">{freshness}</span>
          </div>
          <span className="hidden sm:inline font-mono font-medium text-[#093F3B]">20-Dam Network</span>
        </div>

      </div>
    </header>
  );
};

export default Navbar;
