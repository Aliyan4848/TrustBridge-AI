import React from 'react';
import { AlertCircle, CheckCircle2, ShieldCheck } from 'lucide-react';
import { TrustScoreBreakdown as TrustScoreType } from '../types';

export const TrustScoreBreakdown: React.FC<{ data: TrustScoreType }> = ({ data }) => {
  const entries = [
    { key: 'verified_ratings', label: 'Verified Customer Ratings' },
    { key: 'complaint_resolution', label: 'Complaint Resolution Rate' },
    { key: 'offer_compliance', label: 'Offer Compliance' },
    { key: 'merchant_response', label: 'Merchant Response Performance' },
    { key: 'repeat_issue_free', label: 'Repeat Issue Free Record' },
  ];

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
      <div className="flex items-start justify-between gap-4 mb-4">
        <div>
          <h3 className="text-base font-semibold text-navy-950 flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-emerald-600" />
            Deterministic Trust Score Breakdown
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Computed deterministically in backend code. Pending & unverified complaints do not penalize merchants.
          </p>
        </div>
        <div className="text-right">
          <div className="text-3xl font-bold text-navy-950">{data.overall_score}</div>
          <div className="text-xs text-slate-500">out of 100</div>
        </div>
      </div>

      {data.insufficient_data && (
        <div className="mb-4 p-3 rounded-lg bg-amber-50 border border-amber-200 text-amber-800 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          Insufficient Data Indicator: Fewer than 2 verified reviews and 2 finalized disputes; baseline weights applied.
        </div>
      )}

      <div className="space-y-3">
        {entries.map(({ key, label }) => {
          const item = data.explanation[key];
          if (!item) return null;
          return (
            <div key={key} className="space-y-1">
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium text-slate-700">
                  {label} <span className="text-slate-400">({item.weight})</span>
                </span>
                <span className="font-semibold text-navy-900">{item.raw_score}/100</span>
              </div>
              <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                <div
                  className="h-full bg-emerald-600 rounded-full transition-all"
                  style={{ width: `${Math.min(100, Math.max(0, item.raw_score))}%` }}
                />
              </div>
              <p className="text-[11px] text-slate-500">{item.detail}</p>
            </div>
          );
        })}
      </div>

      <div className="mt-4 pt-3 border-t border-slate-100 space-y-1">
        {data.limitations.map((lim, idx) => (
          <div key={idx} className="flex items-start gap-1.5 text-[11px] text-slate-500">
            <CheckCircle2 className="w-3.5 h-3.5 text-slate-400 shrink-0 mt-0.5" />
            <span>{lim}</span>
          </div>
        ))}
      </div>
    </div>
  );
};
