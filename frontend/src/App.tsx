import React from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { RoleProvider } from './context/RoleContext';
import { DemoBanner } from './components/DemoBanner';
import { Navbar } from './components/Navbar';
import { LandingPage } from './pages/LandingPage';
import { MerchantDirectoryPage } from './pages/MerchantDirectoryPage';
import { MerchantProfilePage } from './pages/MerchantProfilePage';
import { CustomerDashboardPage } from './pages/CustomerDashboardPage';
import { SubmitComplaintPage } from './pages/SubmitComplaintPage';
import { ComplaintDetailPage } from './pages/ComplaintDetailPage';
import { MerchantDashboardPage } from './pages/MerchantDashboardPage';
import { ModeratorDashboardPage } from './pages/ModeratorDashboardPage';

export const App: React.FC = () => {
  return (
    <RoleProvider>
      <BrowserRouter>
        <div className="min-h-screen flex flex-col bg-slate-50">
          <DemoBanner />
          <Navbar />
          <main className="flex-1">
            <Routes>
              <Route path="/" element={<LandingPage />} />
              <Route path="/merchants" element={<MerchantDirectoryPage />} />
              <Route path="/merchants/:id" element={<MerchantProfilePage />} />
              <Route path="/customer" element={<CustomerDashboardPage />} />
              <Route path="/submit-complaint" element={<SubmitComplaintPage />} />
              <Route path="/complaints/:id" element={<ComplaintDetailPage />} />
              <Route path="/merchant-portal" element={<MerchantDashboardPage />} />
              <Route path="/moderator" element={<ModeratorDashboardPage />} />
            </Routes>
          </main>
          <footer className="border-t border-slate-200 bg-white py-4 text-center text-xs text-slate-500">
            TrustBridge AI • BuildSprint 2026 (GDG Peshawar × Bogo Liv) • Synthetic Mock Data Only
          </footer>
        </div>
      </BrowserRouter>
    </RoleProvider>
  );
};

export default App;
