import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, BarChart3, Lightbulb } from 'lucide-react';
import { api } from '../api/client';
import { Complaint, TrustScoreBreakdown as TrustType } from '../types';
import { useRole } from '../context/RoleContext';
import { StatusBadge } from '../components/StatusBadge';
import { TrustScoreBreakdown } from '../components/TrustScoreBreakdown';

export const MerchantDashboardPage: React.FC = () => {
  const { currentUser } = useRole();
  const merchantId = currentUser?.merchant_id || 'm-01';

  const [complaints, setComplaints] = useState<Complaint[]>([]);
  const [trust, setTrust] = useState<TrustType | null>(null);
  const [patterns, setPatterns] = useState<{
    total_complaints: number;
    by_category: { category: string; count: number; percentage: number; cases: string[] }[];
    preventive_recommendations: string[];
  } | null>(null);

  useEffect(() => {
    api.listComplaints({ merchant_id: merchantId }).then((r) => setComplaints(r.complaints));
    api.getMerchant(merchantId).then((r) => setTrust(r.trust_score));
    api.getMerchantPatterns(merchantId).then(setPatterns);
  }, [merchantId]);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-950">Merchant Portal & Pattern Intelligence</h1>
        <p className="text-sm text-slate-600">
          Viewing data for merchant <strong>{merchantId}</strong>. Respond to disputes with counter-evidence and review recurring patterns.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
            <div className="p-4 border-b border-slate-100 font-semibold text-navy-950 text-sm">
              Active Complaint Inbox ({complaints.length})
            </div>
            <div className="divide-y divide-slate-100">
              {complaints.map((c) => (
                <Link
                  key={c.id}
                  to={`/complaints/${c.id}`}
                  className="p-4 flex items-center justify-between gap-3 hover:bg-slate-50 transition"
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-mono font-semibold text-slate-600">{c.case_number}</span>
                      <StatusBadge value={c.status} />
                    </div>
                    <div className="text-sm font-semibold text-navy-900">{c.category}</div>
                    <p className="text-xs text-slate-600 line-clamp-1">{c.description}</p>
                  </div>
                  <ArrowRight className="w-4 h-4 text-slate-400 shrink-0" />
                </Link>
              ))}
            </div>
          </div>

          {patterns && (
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
              <h2 className="text-base font-semibold text-navy-950 flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-indigo-600" />
                Complaint Pattern Intelligence (Total Historical + Active: {patterns.total_complaints})
              </h2>
              <div className="space-y-2">
                {patterns.by_category.map((cat) => (
                  <div key={cat.category} className="space-y-1 text-xs">
                    <div className="flex justify-between">
                      <span className="font-medium text-slate-700">{cat.category}</span>
                      <span className="text-slate-600">{cat.count} cases ({cat.percentage}%)</span>
                    </div>
                    <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                      <div className="h-full bg-indigo-600 rounded-full" style={{ width: `${cat.percentage}%` }} />
                    </div>
                  </div>
                ))}
              </div>
              <div className="pt-3 border-t border-slate-100 space-y-2">
                <div className="text-xs font-semibold text-navy-900 flex items-center gap-1.5">
                  <Lightbulb className="w-4 h-4 text-amber-500" /> Preventive Action Recommendations
                </div>
                {patterns.preventive_recommendations.map((rec, i) => (
                  <div key={i} className="p-2.5 rounded-lg bg-amber-50/70 border border-amber-200 text-xs text-amber-950">
                    {rec}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <div>{trust && <TrustScoreBreakdown data={trust} />}</div>
      </div>
    </div>
  );
};
