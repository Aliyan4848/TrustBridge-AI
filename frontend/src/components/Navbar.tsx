import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Scale, Store, UserCheck, Shield, FileWarning } from 'lucide-react';
import { useRole } from '../context/RoleContext';

export const Navbar: React.FC = () => {
  const { pathname } = useLocation();
  const { users, currentUser, setCurrentUserId } = useRole();

  const quickPersonas = users.filter((u) =>
    ['cust-01', 'merch-user-01', 'merch-user-02', 'mod-01'].includes(u.id)
  );

  const navLink = (to: string, label: string, icon: React.ReactNode) => {
    const active = pathname === to || (to !== '/' && pathname.startsWith(to));
    return (
      <Link
        to={to}
        className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition ${
          active
            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
            : 'text-slate-600 hover:text-navy-900 hover:bg-slate-100'
        }`}
      >
        {icon}
        {label}
      </Link>
    );
  };

  return (
    <header className="bg-white border-b border-slate-200 sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between gap-4">
        <Link to="/" className="flex items-center gap-2.5 shrink-0">
          <div className="w-9 h-9 rounded-lg bg-navy-900 text-emerald-400 flex items-center justify-center shadow-sm">
            <Scale className="w-5 h-5" />
          </div>
          <div>
            <div className="text-base font-bold text-navy-950 leading-tight">TrustBridge AI</div>
            <div className="text-[11px] text-slate-500 leading-tight">Beyond Reviews. Towards Resolution.</div>
          </div>
        </Link>

        <nav className="hidden md:flex items-center gap-1">
          {navLink('/merchants', 'Merchants', <Store className="w-4 h-4" />)}
          {navLink('/customer', 'Customer', <UserCheck className="w-4 h-4" />)}
          {navLink('/merchant-portal', 'Merchant Portal', <FileWarning className="w-4 h-4" />)}
          {navLink('/moderator', 'Moderator', <Shield className="w-4 h-4" />)}
        </nav>

        <div className="flex items-center gap-2">
          <label htmlFor="demo-role-select" className="text-xs font-medium text-slate-500 hidden sm:inline">
            Demo Role:
          </label>
          <select
            id="demo-role-select"
            value={currentUser?.id || 'cust-01'}
            onChange={(e) => setCurrentUserId(e.target.value)}
            className="text-xs sm:text-sm bg-slate-50 border border-slate-300 rounded-lg px-2.5 py-1.5 font-medium text-navy-900 focus:outline-none focus:ring-2 focus:ring-emerald-500"
          >
            {quickPersonas.map((u) => (
              <option key={u.id} value={u.id}>
                [{u.role.toUpperCase()}] {u.name}
              </option>
            ))}
          </select>
        </div>
      </div>
    </header>
  );
};
