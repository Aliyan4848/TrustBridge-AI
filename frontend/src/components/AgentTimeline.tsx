import React from 'react';
import { CheckCircle2, Clock, Database, Wrench, XCircle } from 'lucide-react';
import { InvestigationRun } from '../types';

export const AgentTimeline: React.FC<{ runs: InvestigationRun[] }> = ({ runs }) => {
  if (!runs.length) {
    return (
      <div className="bg-slate-50 border border-dashed border-slate-300 rounded-xl p-6 text-center text-sm text-slate-500">
        No AI investigation runs executed yet. Click <strong>Run AI Investigation</strong> above to start Gemini tool execution.
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {runs.map((run) => (
        <div key={run.id} className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-100">
            <div className="flex items-center gap-2">
              <span className="px-2 py-0.5 rounded bg-navy-900 text-white text-xs font-semibold">
                Investigation v{run.version}
              </span>
              <span className="text-xs font-medium text-slate-600">{run.trigger_reason.replace(/_/g, ' ')}</span>
            </div>
            <div className="flex items-center gap-2 text-xs text-slate-500">
              <Clock className="w-3.5 h-3.5" />
              <span>{new Date(run.started_at).toLocaleString()}</span>
              <span
                className={`px-2 py-0.5 rounded-full font-medium ${
                  run.status === 'completed'
                    ? 'bg-emerald-50 text-emerald-700'
                    : run.status === 'failed'
                    ? 'bg-rose-50 text-rose-700'
                    : 'bg-blue-50 text-blue-700'
                }`}
              >
                {run.status}
              </span>
            </div>
          </div>

          {run.error_message && (
            <div className="mt-3 p-3 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800">
              {run.error_message}
            </div>
          )}

          <div className="mt-3 space-y-2.5">
            {run.tool_logs.map((log) => (
              <div key={log.id} className="flex items-start gap-3 p-2.5 rounded-lg bg-slate-50 border border-slate-100">
                <div className="mt-0.5 shrink-0">
                  {log.status === 'completed' ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  ) : (
                    <XCircle className="w-4 h-4 text-rose-600" />
                  )}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-semibold text-navy-900 inline-flex items-center gap-1">
                        <Wrench className="w-3 h-3 text-slate-500" />
                        Step {log.step_number}: {log.tool_name}
                      </span>
                      <span className="text-[11px] px-2 py-0.5 rounded bg-white border border-slate-200 text-slate-600 inline-flex items-center gap-1">
                        <Database className="w-3 h-3 text-emerald-600" />
                        {log.evidence_source}
                      </span>
                    </div>
                    <span className="text-[11px] text-slate-400">{log.duration_ms} ms</span>
                  </div>
                  <p className="text-xs text-slate-600 mt-1 break-words font-mono bg-white p-1.5 rounded border border-slate-100">
                    {log.result_summary}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
};
