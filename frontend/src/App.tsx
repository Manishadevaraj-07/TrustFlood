import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import DashboardOverview from './pages/DashboardOverview';
import PredictPage from './pages/PredictPage';
import MapPage from './pages/MapPage';
import AlertsPage from './pages/AlertsPage';
import ReportsPage from './pages/ReportsPage';

const App: React.FC = () => {
  return (
    <BrowserRouter>
      <div className="min-h-screen flex flex-col bg-[#F4F7F5] font-body text-[#101E1C]">
        <Navbar />
        <main className="flex-1 w-full">
          <Routes>
            <Route path="/" element={<DashboardOverview />} />
            <Route path="/map" element={<MapPage />} />
            <Route path="/predict" element={<PredictPage />} />
            <Route path="/alerts" element={<AlertsPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
        
        <footer className="border-t border-[#D8E0DD] py-6 bg-white mt-auto">
          <div className="max-w-[1180px] mx-auto px-6 text-[13px] text-[#4B5C59]">
            Tamil Nadu Flood Watch — Powered by TrustFlood Architecture — Prototype
          </div>
        </footer>
      </div>
    </BrowserRouter>
  );
};

export default App;