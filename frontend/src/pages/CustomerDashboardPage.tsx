import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, PlusCircle } from 'lucide-react';
import { api } from '../api/client';
import { Complaint } from '../types';
import { StatusBadge } from '../components/StatusBadge';

export const CustomerDashboardPage: React.FC = () => {
  const [complaints, setComplaints] = useState<Complaint[]>([]);

  useEffect(() => {
    api.listComplaints().then((res) => setComplaints(res.complaints));
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-navy-950">Customer Dispute Tracker</h1>
          <p className="text-sm text-slate-600">Track active investigations, AI recommendations, and moderator resolutions.</p>
        </div>
        <Link
          to="/submit-complaint"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-semibold transition"
        >
          <PlusCircle className="w-4 h-4" /> New Complaint
        </Link>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm divide-y divide-slate-100">
        {complaints.map((c) => (
          <Link
            key={c.id}
            to={`/complaints/${c.id}`}
            className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:bg-slate-50 transition"
          >
            <div className="space-y-1">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-xs font-mono font-semibold text-slate-600">{c.case_number}</span>
                <StatusBadge value={c.status} />
                <span className="text-xs font-medium text-navy-900">{c.merchant_name}</span>
              </div>
              <div className="text-sm font-semibold text-navy-950">{c.category}</div>
              <p className="text-xs text-slate-600 line-clamp-1">{c.description}</p>
            </div>
            <div className="flex items-center gap-4 shrink-0">
              <div className="text-right">
                <div className="text-sm font-bold text-navy-900">PKR {c.amount_pkr.toLocaleString()}</div>
                <div className="text-[11px] text-slate-500">{c.purchase_date || 'Date unclear'}</div>
              </div>
              <ArrowRight className="w-4 h-4 text-slate-400" />
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
};
