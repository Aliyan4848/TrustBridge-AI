import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowLeft,
  Bot,
  CheckCircle2,
  FileText,
  FileUp,
  Gavel,
  Send,
  ShieldAlert,
} from 'lucide-react';
import { api } from '../api/client';
import {
  AuditLogItem,
  Complaint,
  EvidenceItem,
  InvestigationRun,
  Merchant,
  MerchantResponseItem,
  ModeratorDecisionItem,
  Offer,
  Product,
  Recommendation,
} from '../types';
import { StatusBadge } from '../components/StatusBadge';
import { AgentTimeline } from '../components/AgentTimeline';
import { ReinvestigationDiff } from '../components/ReinvestigationDiff';
import { useRole } from '../context/RoleContext';
import { moderatorSummary, type SummaryDraft } from '../moderatorSummary';

export const ComplaintDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { currentUser, setCurrentUserId } = useRole();

  const [detail, setDetail] = useState<{
    complaint: Complaint;
    merchant: Merchant;
    customer: { id: string; name: string } | null;
    offer: Offer | null;
    product: Product | null;
    transaction: Record<string, unknown> | null;
    evidence: EvidenceItem[];
    merchant_responses: MerchantResponseItem[];
    investigation_runs: InvestigationRun[];
    recommendations: Recommendation[];
    moderator_decisions: ModeratorDecisionItem[];
    audit_logs: AuditLogItem[];
  } | null>(null);

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');

  // Merchant counter-evidence form
  const [mResponseText, setMResponseText] = useState(
    'Verified POS record KFK-2026-8841 shows this transaction occurred on Saturday 2026-12-19, outside the Monday–Thursday offer window.'
  );
  const [mTxnId, setMTxnId] = useState('txn-flagship-sat');
  const [mProposed, setMProposed] = useState('Complaint rejection per Mon–Thu offer terms');

  // Moderator decision form
  const [modAction, setModAction] = useState('reject');
  const [summaryDraft, setSummaryDraft] = useState<SummaryDraft | null>(null);
  const [modReason, setModReason] = useState('');

  // Evidence upload
  const [evFile, setEvFile] = useState<File | null>(null);

  const isDemo = id === 'case-flagship-30';
  const focusPanel = (panel: string) => {
    requestAnimationFrame(() => {
      const target = document.getElementById(panel);
      target?.focus({ preventScroll: true });
      target?.scrollIntoView({ block: 'start' });
    });
  };

  const load = async () => {
    if (!id) return;
    try {
      const data = await api.getComplaintDetail(id);
      setDetail(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to load case');
    }
  };

  useEffect(() => {
    load();
  }, [id]);

  const handleInvestigate = async () => {
    if (!id) return;
    setBusy(true);
    setError('');
    setInfo('');
    try {
      await api.investigateComplaint(id, 'manual_investigation');
      setInfo('Gemini AI investigation completed.');
      await load();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Investigation failed');
    } finally {
      setBusy(false);
    }
  };

  const handleMerchantSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id) return;
    setBusy(true);
    setError('');
    setInfo('');
    try {
      const res = await api.submitMerchantResponse(id, {
        response_text: mResponseText,
        claim_responses: [{ claim: 'Discount eligibility', stance: 'disputed' }],
        proposed_resolution: mProposed,
        transaction_id: mTxnId.trim() || undefined,
        trigger_reinvestigation: true,
      });
      if (res.reinvestigation_error) {
        setError(`Response saved, but reinvestigation failed: ${res.reinvestigation_error}`);
      } else {
        setInfo('Merchant counter-evidence submitted & adaptive reinvestigation completed.');
      }
      await load();
      if (isDemo && !res.reinvestigation_error) focusPanel('demo-guide');
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Merchant response failed');
    } finally {
      setBusy(false);
    }
  };

  const handleModeratorSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id) return;
    setBusy(true);
    setError('');
    setInfo('');
    try {
      await api.submitModeratorDecision(id, {
        action: modAction,
        final_resolution: modResolution,
        reason: modReason,
      });
      setInfo('Moderator decision recorded and Merchant Trust Score updated.');
      await load();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Moderator action failed');
    } finally {
      setBusy(false);
    }
  };

  const handleUploadEvidence = async () => {
    if (!id || !evFile) return;
    setBusy(true);
    setError('');
    try {
      const fd = new FormData();
      fd.append('evidence_type', 'receipt_image');
      fd.append('file', evFile);
      await api.uploadEvidence(id, fd);
      setEvFile(null);
      setInfo('Evidence uploaded and processed.');
      await load();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setBusy(false);
    }
  };

  if (!detail) {
    return <div className="max-w-7xl mx-auto px-4 py-10 text-sm text-slate-500">Loading dispute workspace...</div>;
  }

  const {
    complaint,
    merchant,
    customer,
    offer,
    evidence,
    merchant_responses,
    investigation_runs,
    recommendations,
    moderator_decisions,
    audit_logs,
  } = detail;

  const latestRec = recommendations[recommendations.length - 1] || null;
  const needsRecord = merchant_responses.length === 0;
  const showGuide = isDemo && moderator_decisions.length === 0;
  const modResolution = moderatorSummary(complaint.id, recommendations, summaryDraft);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link to="/customer" className="inline-flex items-center gap-1.5 text-sm text-slate-600 hover:text-navy-900">
          <ArrowLeft className="w-4 h-4" /> Back to Disputes
        </Link>
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={handleInvestigate}
            disabled={busy}
            className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold transition disabled:opacity-50 ${showGuide && latestRec ? 'text-slate-700 hover:bg-slate-100' : 'bg-emerald-700 hover:bg-emerald-800 text-white'}`}
          >
            <Bot className="w-4 h-4" />
            {busy ? 'Running Gemini Agent...' : recommendations.length ? 'Re-Run AI Investigation' : 'Run AI Investigation'}
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-sm text-rose-800 flex items-start gap-2">
          <AlertTriangle className="w-5 h-5 shrink-0 mt-0.5" />
          <div>{error}</div>
        </div>
      )}
      {info && (
        <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-sm text-emerald-800 flex items-center gap-2">
          <CheckCircle2 className="w-5 h-5 shrink-0" />
          <div>{info}</div>
        </div>
      )}

      {showGuide && (
        <div id="demo-guide" tabIndex={-1} className="scroll-mt-24 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-950">
          <div aria-live="polite" className="flex-1 min-w-[12rem]">
            <p className="font-semibold">
              {!latestRec ? 'Step 1 of 3 · Check the claim' : needsRecord ? 'Step 2 of 3 · Verify the purchase date' : 'Step 3 of 3 · Review the recommendation'}
            </p>
            <p className="mt-1">
              {!latestRec ? 'Run the AI investigation to see whether the receipt proves the customer qualified.'
                : needsRecord ? 'The receipt date is unclear. Submit the prepared sales record as the merchant to check the day of purchase.'
                : 'Compare the findings below. A moderator makes the final decision.'}
            </p>
          </div>
          {latestRec && (
            <button
              disabled={busy}
              onClick={() => {
                setCurrentUserId(needsRecord ? 'merch-user-01' : 'mod-01');
                focusPanel(needsRecord ? 'merchant-response' : 'moderator-review');
              }}
              className="rounded-lg bg-emerald-700 px-4 py-3 text-sm font-semibold text-white hover:bg-emerald-800 disabled:opacity-50"
            >
              {needsRecord ? 'Continue as merchant' : 'Review as moderator'}
            </button>
          )}
        </div>
      )}

      {/* Case Header */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-xs font-mono font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-700">
                {complaint.case_number}
              </span>
              <StatusBadge value={complaint.status} />
              {Boolean(complaint.is_high_value) && (
                <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-red-50 text-red-700 border border-red-200">
                  High-Value Case
                </span>
              )}
            </div>
            <h1 className="text-xl font-bold text-navy-950">{complaint.category} — {merchant?.name}</h1>
            <p className="text-xs text-slate-500">
              Customer: {customer?.name || complaint.user_id} | Purchase Date: <strong>{complaint.purchase_date || 'Unclear'}</strong> | Amount: <strong>PKR {complaint.amount_pkr.toLocaleString()}</strong>
            </p>
          </div>
          <div className="text-right text-xs">
            <div className="text-slate-500">Requested Resolution</div>
            <div className="font-semibold text-navy-900">{complaint.requested_resolution}</div>
          </div>
        </div>

        <p className="text-sm text-slate-700 bg-slate-50 p-3.5 rounded-lg border border-slate-200">
          {complaint.description}
        </p>

        {offer && (
          <div className="text-xs p-3 rounded-lg bg-navy-950/5 border border-navy-900/10 text-navy-900">
            <strong>Linked Offer ({offer.id}):</strong> {offer.title} — <em>"{offer.terms_text}"</em>
          </div>
        )}
      </div>

      {/* Adaptive Reinvestigation Diff (Before vs After) */}
      <ReinvestigationDiff recommendations={recommendations} />

      {/* Latest AI Recommendation */}
      {latestRec && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-slate-100">
            <div>
              <h2 className="text-lg font-bold text-navy-950">
                AI Investigation Recommendation (v{latestRec.version})
              </h2>
              <p className="text-xs text-slate-500">
                Human approval required before any financial or reputation action.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <StatusBadge value={latestRec.confidence_level} />
              {Boolean(latestRec.escalation_required) && (
                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-50 text-red-700 border border-red-200">
                  <ShieldAlert className="w-3.5 h-3.5" /> Escalated to Human
                </span>
              )}
            </div>
          </div>

          <div className="p-4 rounded-xl bg-emerald-50/70 border border-emerald-200 flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="text-xs font-semibold uppercase text-emerald-800">Recommended Action</div>
              <div className="text-lg font-bold text-navy-950">{latestRec.recommended_resolution}</div>
            </div>
            {latestRec.recommended_amount_pkr > 0 && (
              <div className="text-right">
                <div className="text-xs text-slate-600">Simulated Amount</div>
                <div className="text-lg font-bold text-emerald-700">PKR {latestRec.recommended_amount_pkr.toLocaleString()}</div>
              </div>
            )}
          </div>

          <p className="text-sm text-slate-700">{latestRec.complaint_summary}</p>
          <p className="text-xs text-slate-600">
            <strong>Confidence Explanation:</strong> {latestRec.confidence_explanation}
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-1.5">
              <div className="font-semibold text-navy-900">Verified Facts</div>
              <ul className="list-disc list-inside space-y-1 text-slate-700">
                {latestRec.verified_facts_json.map((f, i) => <li key={i}>{f}</li>)}
                {!latestRec.verified_facts_json.length && <li className="text-slate-400">None yet</li>}
              </ul>
            </div>
            <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-1.5">
              <div className="font-semibold text-navy-900">Applicable Policy & Offer Clauses</div>
              <ul className="list-disc list-inside space-y-1 text-slate-700">
                {latestRec.applicable_policy_references_json.map((p, i) => <li key={i}>{p}</li>)}
              </ul>
            </div>
            <div className="p-3.5 rounded-lg bg-amber-50/70 border border-amber-200 space-y-1.5">
              <div className="font-semibold text-amber-900">Missing Information</div>
              <ul className="list-disc list-inside space-y-1 text-amber-900">
                {latestRec.missing_information_json.map((m, i) => <li key={i}>{m}</li>)}
                {!latestRec.missing_information_json.length && <li className="text-emerald-700">All critical fields verified</li>}
              </ul>
            </div>
            <div className="p-3.5 rounded-lg bg-rose-50/70 border border-rose-200 space-y-1.5">
              <div className="font-semibold text-rose-900">Contradictions Detected</div>
              <ul className="list-disc list-inside space-y-1 text-rose-900">
                {latestRec.contradictions_json.map((c, i) => <li key={i}>{c}</li>)}
                {!latestRec.contradictions_json.length && <li className="text-slate-500">No contradictions detected</li>}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Evidence + Merchant Counter-Evidence + Moderator Approval */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
          <h3 className="text-base font-semibold text-navy-950 flex items-center gap-2">
            <FileText className="w-4 h-4 text-emerald-600" /> Submitted Evidence ({evidence.length})
          </h3>
          <div className="space-y-2.5">
            {evidence.map((ev) => (
              <div key={ev.id} className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-navy-900">{ev.filename}</span>
                  <span className="px-2 py-0.5 rounded bg-white border border-slate-200 text-slate-600">
                    {ev.uploaded_by_role} • {ev.evidence_type}
                  </span>
                </div>
                <p className="text-slate-600">{ev.extracted_summary}</p>
              </div>
            ))}
          </div>
          <div className="pt-2 border-t border-slate-100 flex items-center gap-2">
            <label className="flex-1 flex items-center gap-2 px-3 py-2 border border-dashed border-slate-300 rounded-lg cursor-pointer text-xs text-slate-600 hover:bg-slate-50">
              <FileUp className="w-4 h-4 text-emerald-600" />
              <span>{evFile ? evFile.name : 'Upload additional evidence...'}</span>
              <input type="file" accept=".png,.jpg,.jpeg,.webp,.pdf,.txt" className="hidden" onChange={(e) => setEvFile(e.target.files?.[0] || null)} />
            </label>
            <button
              onClick={handleUploadEvidence}
              disabled={!evFile || busy}
              className="px-3 py-2 rounded-lg bg-navy-900 text-white text-xs font-medium disabled:opacity-40"
            >
              Upload
            </button>
          </div>
        </div>

        {/* Merchant Counter-Evidence Panel */}
        <div id="merchant-response" tabIndex={-1} className="scroll-mt-24 bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-semibold text-navy-950">Merchant Response & Counter-Evidence</h3>
            {currentUser?.role !== 'merchant' && (
              <button
                onClick={() => setCurrentUserId('merch-user-01')}
                className="text-xs text-emerald-700 hover:underline font-medium"
              >
                Switch to Demo Merchant
              </button>
            )}
          </div>

          {merchant_responses.map((mr) => (
            <div key={mr.id} className="p-3 rounded-lg bg-indigo-50/50 border border-indigo-200 text-xs space-y-1">
              <div className="font-semibold text-navy-900">Proposed: {mr.proposed_resolution}</div>
              <p className="text-slate-700">{mr.response_text}</p>
            </div>
          ))}

          {currentUser?.role === 'merchant' ? (
            <form onSubmit={handleMerchantSubmit} className="space-y-3 text-xs">
              <div>
                <label className="block font-medium text-slate-700 mb-1">POS Transaction ID (Synthetic Counter-Evidence)</label>
                <input
                  type="text"
                  value={mTxnId}
                  onChange={(e) => setMTxnId(e.target.value)}
                  placeholder="e.g. txn-flagship-sat"
                  className="w-full border border-slate-300 rounded-lg px-2.5 py-1.5"
                />
              </div>
              <div>
                <label className="block font-medium text-slate-700 mb-1">Response Explanation</label>
                <textarea
                  rows={2}
                  required
                  value={mResponseText}
                  onChange={(e) => setMResponseText(e.target.value)}
                  className="w-full border border-slate-300 rounded-lg p-2"
                />
              </div>
              <div>
                <label className="block font-medium text-slate-700 mb-1">Proposed Resolution</label>
                <input
                  type="text"
                  required
                  value={mProposed}
                  onChange={(e) => setMProposed(e.target.value)}
                  className="w-full border border-slate-300 rounded-lg px-2.5 py-1.5"
                />
              </div>
              <button
                type="submit"
                disabled={busy}
                className="w-full py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white font-semibold inline-flex items-center justify-center gap-1.5 disabled:opacity-50"
              >
                <Send className="w-3.5 h-3.5" /> {busy ? 'Checking evidence...' : 'Submit evidence and recheck the claim'}
              </button>
            </form>
          ) : (
            <p className="text-xs text-slate-500">
              Switch to a Merchant role to submit counter-evidence and trigger adaptive reinvestigation.
            </p>
          )}
        </div>
      </div>

      {/* Moderator Human Approval Panel */}
      <div id="moderator-review" tabIndex={-1} className="scroll-mt-24 bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-semibold text-navy-950 flex items-center gap-2">
            <Gavel className="w-4 h-4 text-navy-900" /> Human Moderator Approval
          </h3>
          {currentUser?.role !== 'moderator' && (
            <button
              onClick={() => setCurrentUserId('mod-01')}
              className="text-xs text-emerald-700 hover:underline font-medium"
            >
              Switch to Demo Moderator
            </button>
          )}
        </div>

        {moderator_decisions.map((md) => (
          <div key={md.id} className="p-3.5 rounded-lg bg-emerald-50 border border-emerald-200 text-xs space-y-1">
            <div className="font-bold text-emerald-900 uppercase">
              Decision: {md.action} — {md.final_resolution}
            </div>
            <p className="text-emerald-800">{md.reason}</p>
          </div>
        ))}

        {currentUser?.role === 'moderator' ? (
          <form onSubmit={handleModeratorSubmit} className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
            <select
              value={modAction}
              onChange={(e) => setModAction(e.target.value)}
              className="border border-slate-300 rounded-lg px-2.5 py-2 bg-white"
            >
              <option value="approve">Approve AI Recommendation</option>
              <option value="reject">Reject Complaint</option>
              <option value="request_evidence">Request Additional Evidence</option>
              <option value="escalate">Escalate Further</option>
              <option value="override">Override & Resolve</option>
            </select>
            <input
              type="text"
              required
              value={modResolution}
              onChange={(e) => setSummaryDraft({ caseId: complaint.id, text: e.target.value })}
              aria-label="Final resolution summary"
              placeholder="Final resolution summary..."
              className="border border-slate-300 rounded-lg px-2.5 py-2"
            />
            <input
              type="text"
              required
              value={modReason}
              onChange={(e) => setModReason(e.target.value)}
              placeholder="Documented moderator reason..."
              className="border border-slate-300 rounded-lg px-2.5 py-2"
            />
            <button
              type="submit"
              disabled={busy}
              className="md:col-span-3 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-800 text-white font-semibold transition disabled:opacity-50"
            >
              Finalize Human Decision
            </button>
          </form>
        ) : (
          <p className="text-xs text-slate-500">
            Server-side authorization enforces that only Moderators can finalize dispute outcomes.
          </p>
        )}
      </div>

      {/* Transparent Agent Tool Timeline */}
      <div className="space-y-3">
        <h2 className="text-lg font-bold text-navy-950">Transparent AI Tool Execution Timeline</h2>
        <AgentTimeline runs={investigation_runs} />
      </div>

      {/* Audit Log */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-2">
        <h3 className="text-sm font-semibold text-navy-950">State Transition & Audit Log</h3>
        <div className="space-y-1.5 text-xs">
          {audit_logs.map((a) => (
            <div key={a.id} className="flex flex-wrap items-center justify-between gap-2 py-1.5 border-b border-slate-100 last:border-0">
              <span>
                <strong className="text-navy-900">{a.action}</strong> ({a.actor_role}) — {a.old_value ? `${a.old_value} → ` : ''}{a.new_value} {a.details ? `• ${a.details}` : ''}
              </span>
              <span className="text-slate-400">{new Date(a.created_at).toLocaleString()}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
