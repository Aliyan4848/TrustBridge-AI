import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, CheckCircle2, RefreshCw, Scale, ShieldCheck, Store } from 'lucide-react';

export const LandingPage: React.FC = () => {
  return (
    <div className="max-w-7xl mx-auto px-4 py-10 space-y-12">
      <section className="bg-navy-950 text-white rounded-2xl p-6 md:p-12 shadow-lg border border-navy-800">
        <div className="max-w-3xl space-y-5">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/15 border border-emerald-400/30 text-emerald-300 text-xs font-medium">
            <Scale className="w-3.5 h-3.5" />
            BuildSprint 2026 — Category 3: AI Agents for Trust & Support
          </div>
          <h1 className="text-3xl md:text-5xl font-bold tracking-tight !leading-tight text-balance">
            Did the customer qualify for <span className="text-emerald-400">30% off?</span>
          </h1>
          <p className="text-slate-300 text-base md:text-lg leading-relaxed">
            A customer paid PKR 4,000 and wants PKR 1,200 back. The offer runs Monday through Thursday,
            but the receipt date is unreadable. See how TrustBridge AI checks the claim and helps a moderator decide.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <Link
              to="/complaints/case-flagship-30"
              className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-navy-950 font-semibold text-sm transition shadow-sm"
            >
              Try the discount dispute
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/merchants"
              className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-navy-800 hover:bg-navy-700 text-white font-medium text-sm border border-navy-700 transition"
            >
              <Store className="w-4 h-4" />
              Explore demo merchants
            </Link>
          </div>
        </div>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-2.5">
          <div className="w-10 h-10 rounded-lg bg-emerald-50 text-emerald-700 flex items-center justify-center">
            <CheckCircle2 className="w-5 h-5" />
          </div>
          <h2 className="font-semibold text-navy-950">1. Check the receipt</h2>
          <p className="text-sm text-slate-600 leading-relaxed">
            Gemini compares the receipt with the offer terms and flags the missing date. You can inspect each check in the timeline.
          </p>
        </div>

        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-2.5">
          <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-700 flex items-center justify-center">
            <RefreshCw className="w-5 h-5" />
          </div>
          <h2 className="font-semibold text-navy-950">2. Add the missing date</h2>
          <p className="text-sm text-slate-600 leading-relaxed">
            Switch to the merchant and submit the prepared sales record. Compare the new recommendation with the first one.
          </p>
        </div>

        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-2.5">
          <div className="w-10 h-10 rounded-lg bg-navy-900/5 text-navy-900 flex items-center justify-center">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <h2 className="font-semibold text-navy-950">3. Review the decision</h2>
          <p className="text-sm text-slate-600 leading-relaxed">
            As moderator, check the evidence and approve, override or request more information. The AI cannot issue a refund.
          </p>
        </div>
      </section>
    </div>
  );
};
