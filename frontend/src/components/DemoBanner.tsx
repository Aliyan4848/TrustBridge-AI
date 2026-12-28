import React, { useState } from 'react';
import { AlertTriangle, RotateCcw, ShieldCheck } from 'lucide-react';
import { useRole } from '../context/RoleContext';

export const DemoBanner: React.FC = () => {
  const { geminiConfigured, healthUnavailable, storageMode, resetDemo } = useRole();
  const [resetting, setResetting] = useState(false);

  const handleReset = async () => {
    setResetting(true);
    try {
      await resetDemo();
    } finally {
      setResetting(false);
    }
  };

  return (
    <div className="bg-navy-950 text-slate-200 text-xs border-b border-navy-800">
      <div className="max-w-7xl mx-auto px-4 py-2 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-3 flex-wrap">
          <span className="inline-flex items-center gap-1.5 font-medium text-emerald-400">
            <ShieldCheck className="w-3.5 h-3.5" />
            Synthetic Demo Environment
          </span>
          <span className="text-slate-400 hidden sm:inline">|</span>
          <span className="text-slate-300">{storageMode}</span>
          {healthUnavailable && (
            <span role="status" className="inline-flex items-center gap-1 text-amber-300 bg-amber-950/60 border border-amber-700/50 px-2 py-0.5 rounded">
              <AlertTriangle className="w-3 h-3" />
              Service temporarily unavailable. Retrying automatically.
            </span>
          )}
          {geminiConfigured === false && (
            <span className="inline-flex items-center gap-1 text-amber-300 bg-amber-950/60 border border-amber-700/50 px-2 py-0.5 rounded">
              <AlertTriangle className="w-3 h-3" />
              Gemini API Key Unset (set GEMINI_API_KEY on server for live Gemini)
            </span>
          )}
        </div>
        <button
          onClick={handleReset}
          disabled={resetting}
          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded bg-navy-800 hover:bg-navy-700 text-slate-100 border border-navy-700 transition disabled:opacity-50"
          title="Reset all complaints, investigations, and trust scores to clean initial synthetic state"
        >
          <RotateCcw className={`w-3 h-3 ${resetting ? 'animate-spin' : ''}`} />
          {resetting ? 'Resetting...' : 'Reset Demo Data'}
        </button>
      </div>
    </div>
  );
};
