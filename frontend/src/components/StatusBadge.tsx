import React from 'react';

const STATUS_STYLES: Record<string, string> = {
  Submitted: 'bg-slate-100 text-slate-700 border-slate-200',
  Investigating: 'bg-blue-50 text-blue-700 border-blue-200',
  'Awaiting Customer Evidence': 'bg-amber-50 text-amber-800 border-amber-200',
  'Awaiting Merchant Response': 'bg-amber-50 text-amber-800 border-amber-200',
  Reinvestigating: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  'Recommendation Ready': 'bg-teal-50 text-teal-700 border-teal-200',
  'Human Review': 'bg-purple-50 text-purple-800 border-purple-200',
  Approved: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  Resolved: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  Rejected: 'bg-rose-50 text-rose-800 border-rose-200',
  Escalated: 'bg-red-50 text-red-800 border-red-200',
  High: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  Medium: 'bg-amber-50 text-amber-800 border-amber-200',
  Low: 'bg-orange-50 text-orange-800 border-orange-200',
  'Insufficient evidence': 'bg-rose-50 text-rose-800 border-rose-200',
};

export const StatusBadge: React.FC<{ value: string }> = ({ value }) => {
  const cls = STATUS_STYLES[value] || 'bg-slate-100 text-slate-700 border-slate-200';
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${cls}`}>
      {value}
    </span>
  );
};
