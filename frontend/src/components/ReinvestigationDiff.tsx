import React from 'react';
import { ArrowRight, CheckCircle, RefreshCw, Sparkles } from 'lucide-react';
import { Recommendation } from '../types';
import { StatusBadge } from './StatusBadge';

export const ReinvestigationDiff: React.FC<{ recommendations: Recommendation[] }> = ({ recommendations }) => {
  if (recommendations.length < 2) {
    return null;
  }

  const prev = recommendations[recommendations.length - 2];
  const curr = recommendations[recommendations.length - 1];

  return (
    <div className="bg-white rounded-xl border-2 border-indigo-200 p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
        <h3 className="text-base font-bold text-navy-950 flex items-center gap-2">
          <RefreshCw className="w-5 h-5 text-indigo-600" />
          What changed? (v{prev.version} <ArrowRight className="w-4 h-4 inline" /> v{curr.version})
        </h3>
        <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
          {prev.recommended_resolution === curr.recommended_resolution ? 'Same recommendation' : 'Recommendation changed'}
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
        <div className="p-4 rounded-lg bg-slate-50 border border-slate-200">
          <div className="text-xs font-semibold text-slate-500 uppercase tracking-wide mb-1">
            Previous Recommendation (v{prev.version})
          </div>
          <div className="flex flex-wrap items-center gap-2 mb-2">
            <span className="text-sm font-bold text-navy-900">{prev.recommended_resolution}</span>
            <StatusBadge value={prev.confidence_level} />
          </div>
          <p className="text-xs text-slate-600 mb-2">{prev.complaint_summary}</p>
          {prev.missing_information_json.length > 0 && (
            <div className="text-xs text-amber-800 bg-amber-50 p-2 rounded border border-amber-200">
              <strong>Missing then:</strong> {prev.missing_information_json.join('; ')}
            </div>
          )}
        </div>

        <div className="p-4 rounded-lg bg-emerald-50/50 border border-emerald-200">
          <div className="text-xs font-semibold text-emerald-700 uppercase tracking-wide mb-1">
            Updated Recommendation (v{curr.version})
          </div>
          <div className="flex flex-wrap items-center gap-2 mb-2">
            <span className="text-sm font-bold text-navy-900">{curr.recommended_resolution}</span>
            <StatusBadge value={curr.confidence_level} />
          </div>
          <p className="text-xs text-slate-700 mb-2">{curr.complaint_summary}</p>
          {curr.applicable_policy_references_json.length > 0 && (
            <div className="text-xs text-navy-900 bg-white p-2 rounded border border-emerald-200">
              <strong>Quoted Policy/Term:</strong> {curr.applicable_policy_references_json.join(' | ')}
            </div>
          )}
        </div>
      </div>

      <div className="space-y-3 text-xs">
        {curr.reason_for_change && (
          <div className="p-3 rounded-lg bg-indigo-50 border border-indigo-200 text-indigo-950">
            <strong className="inline-flex items-center gap-1">
              <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
              Reason for Change:
            </strong>{' '}
            {curr.reason_for_change}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
            <div className="font-semibold text-navy-900 mb-1.5">Changed Findings</div>
            <ul className="list-disc list-inside space-y-1 text-slate-700">
              {curr.changes_from_previous_json.map((c, i) => (
                <li key={i}>{c}</li>
              ))}
            </ul>
          </div>
          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
            <div className="font-semibold text-navy-900 mb-1.5 flex items-center gap-1">
              <CheckCircle className="w-3.5 h-3.5 text-emerald-600" />
              Unchanged Valid Findings
            </div>
            <ul className="list-disc list-inside space-y-1 text-slate-700">
              {curr.unchanged_findings_json.map((u, i) => (
                <li key={i}>{u}</li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};
