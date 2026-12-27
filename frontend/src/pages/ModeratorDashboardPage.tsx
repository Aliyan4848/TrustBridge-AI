import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Shield } from 'lucide-react';
import { api } from '../api/client';
import { Complaint } from '../types';
import { StatusBadge } from '../components/StatusBadge';

export const ModeratorDashboardPage: React.FC = () => {
  const [complaints, setComplaints] = useState<Complaint[]>([]);

  useEffect(() => {
    api.listComplaints().then((r) => setComplaints(r.complaints));
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-950 flex items-center gap-2">
          <Shield className="w-6 h-6 text-emerald-600" /> Moderator Review Queue
        </h1>
        <p className="text-sm text-slate-600">
          Inspect AI recommendations, verify confidence indicators, and approve or override dispute outcomes.
        </p>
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
                {c.latest_recommendation && (
                  <StatusBadge value={c.latest_recommendation.confidence_level} />
                )}
              </div>
              <div className="text-sm font-semibold text-navy-950">
                {c.category} — {c.merchant_name}
              </div>
              {c.latest_recommendation && (
                <div className="text-xs text-emerald-700 font-medium">
                  AI Recommendation: {c.latest_recommendation.recommended_resolution} (v{c.latest_recommendation.version})
                </div>
              )}
            </div>
            <div className="flex items-center gap-3 shrink-0">
              <span className="text-sm font-bold text-navy-900">PKR {c.amount_pkr.toLocaleString()}</span>
              <ArrowRight className="w-4 h-4 text-slate-400" />
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
};
