import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { FileUp } from 'lucide-react';
import { api } from '../api/client';
import { Merchant, Offer } from '../types';
import { useRole } from '../context/RoleContext';

const CATEGORIES = [
  'Advertised discount not applied',
  'Incorrect product',
  'Damaged product',
  'Product quality issue',
  'Misleading offer',
  'Refund dispute',
  'Incorrect billing',
  'Poor service',
  'Duplicate charge',
  'Other',
];

export const SubmitComplaintPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { currentUser } = useRole();

  const [merchants, setMerchants] = useState<Merchant[]>([]);
  const [offers, setOffers] = useState<Offer[]>([]);
  const [merchantId, setMerchantId] = useState(searchParams.get('merchant') || 'm-01');
  const [offerId, setOfferId] = useState('');
  const [category, setCategory] = useState(CATEGORIES[0]);
  const [purchaseDate, setPurchaseDate] = useState('');
  const [amountPkr, setAmountPkr] = useState('4000');
  const [requestedResolution, setRequestedResolution] = useState('Discount correction');
  const [description, setDescription] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.listMerchants().then((res) => setMerchants(res.merchants));
  }, []);

  useEffect(() => {
    if (!merchantId) return;
    api.getMerchant(merchantId).then((res) => {
      setOffers(res.offers);
      setOfferId(res.offers[0]?.id || '');
    });
  }, [merchantId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const res = await api.createComplaint({
        merchant_id: merchantId,
        offer_id: offerId || undefined,
        category,
        description,
        purchase_date: purchaseDate.trim() || 'unclear',
        amount_pkr: Number(amountPkr),
        requested_resolution: requestedResolution,
      });

      if (file) {
        const fd = new FormData();
        fd.append('evidence_type', 'receipt_image');
        fd.append('file', file);
        await api.uploadEvidence(res.complaint.id, fd);
      }

      navigate(`/complaints/${res.complaint.id}`);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to submit complaint');
    } finally {
      setSubmitting(false);
    }
  };

  if (currentUser && currentUser.role !== 'customer') {
    return (
      <div className="max-w-2xl mx-auto px-4 py-10">
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-5 text-sm text-amber-900">
          Switch the Demo Role in the top bar to <strong>CUSTOMER</strong> to register a new complaint.
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-5">
        <div>
          <h1 className="text-xl font-bold text-navy-950">Register a Dispute / Complaint</h1>
          <p className="text-xs text-slate-500 mt-1">
            Provide factual details and supporting evidence (receipt image, PDF, or text). Gemini will investigate using merchant policies and offer terms.
          </p>
        </div>

        {error && (
          <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800">{error}</div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4 text-sm">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Merchant</label>
              <select
                value={merchantId}
                onChange={(e) => setMerchantId(e.target.value)}
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white"
              >
                {merchants.map((m) => (
                  <option key={m.id} value={m.id}>{m.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Related Offer (Optional)</label>
              <select
                value={offerId}
                onChange={(e) => setOfferId(e.target.value)}
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white"
              >
                <option value="">None / General</option>
                {offers.map((o) => (
                  <option key={o.id} value={o.id}>{o.title}</option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Category</label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white"
              >
                {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Purchase Date (YYYY-MM-DD)</label>
              <input
                type="text"
                value={purchaseDate}
                onChange={(e) => setPurchaseDate(e.target.value)}
                placeholder="e.g. 2026-12-22 or leave blank"
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Bill Amount (PKR)</label>
              <input
                type="number"
                required
                min={1}
                value={amountPkr}
                onChange={(e) => setAmountPkr(e.target.value)}
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Requested Resolution</label>
            <input
              type="text"
              required
              value={requestedResolution}
              onChange={(e) => setRequestedResolution(e.target.value)}
              className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Complaint Description</label>
            <textarea
              required
              rows={3}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Describe what happened..."
              className="w-full border border-slate-300 rounded-lg p-3 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Supporting Evidence (PNG, JPEG, WEBP, PDF, TXT — max 5 MB)
            </label>
            <label className="flex items-center gap-2 px-3 py-2.5 border border-dashed border-slate-300 rounded-lg cursor-pointer hover:bg-slate-50 text-xs text-slate-600">
              <FileUp className="w-4 h-4 text-emerald-600" />
              <span>{file ? file.name : 'Choose receipt image or document...'}</span>
              <input
                type="file"
                accept=".png,.jpg,.jpeg,.webp,.pdf,.txt"
                className="hidden"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
              />
            </label>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm transition disabled:opacity-50"
          >
            {submitting ? 'Submitting...' : 'Submit Complaint'}
          </button>
        </form>
      </div>
    </div>
  );
};
