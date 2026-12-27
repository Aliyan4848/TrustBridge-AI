import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { AlertCircle, ArrowLeft, FileWarning, MapPin, Star, Tag } from 'lucide-react';
import { api } from '../api/client';
import { Merchant, Offer, Product, TrustScoreBreakdown as TrustType } from '../types';
import { TrustScoreBreakdown } from '../components/TrustScoreBreakdown';
import { StatusBadge } from '../components/StatusBadge';
import { useRole } from '../context/RoleContext';

export const MerchantProfilePage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { currentUser } = useRole();
  const [data, setData] = useState<{
    merchant: Merchant;
    products: Product[];
    offers: Offer[];
    policies: { id: string; policy_type: string; title: string; clauses_json: string[]; max_claim_days: number }[];
    reviews: { id: string; user_id: string; overall_rating: number; quality_rating: number; comment: string; state: string; created_at: string }[];
    trust_score: TrustType;
    complaint_stats: { total_complaints: number; by_category: { category: string; count: number }[]; unresponded_count: number };
  } | null>(null);
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState('');
  const [txnId, setTxnId] = useState('');
  const [reviewMsg, setReviewMsg] = useState('');

  const load = () => {
    if (!id) return;
    api.getMerchant(id).then(setData).catch(() => {});
  };

  useEffect(() => {
    load();
  }, [id]);

  const handleReviewSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id) return;
    setReviewMsg('');
    try {
      await api.createReview({
        merchant_id: id,
        transaction_id: txnId.trim() || undefined,
        overall_rating: rating,
        quality_rating: rating,
        comment,
      });
      setComment('');
      setTxnId('');
      setReviewMsg('Review submitted!');
      load();
    } catch (err: unknown) {
      setReviewMsg(err instanceof Error ? err.message : 'Failed to submit review');
    }
  };

  if (!data) {
    return <div className="max-w-7xl mx-auto px-4 py-10 text-sm text-slate-500">Loading merchant profile...</div>;
  }

  const { merchant, products, offers, policies, reviews, trust_score, complaint_stats } = data;

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <Link to="/merchants" className="inline-flex items-center gap-1.5 text-sm text-slate-600 hover:text-navy-900">
        <ArrowLeft className="w-4 h-4" /> Back to Directory
      </Link>

      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1.5">
          <div className="text-xs font-semibold uppercase tracking-wider text-emerald-700">{merchant.category}</div>
          <h1 className="text-2xl font-bold text-navy-950">{merchant.name}</h1>
          <p className="text-sm text-slate-500 flex items-center gap-1">
            <MapPin className="w-4 h-4" /> {merchant.location}
          </p>
          <p className="text-sm text-slate-700">{merchant.description}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            to={`/submit-complaint?merchant=${merchant.id}`}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-sm font-medium transition"
          >
            <FileWarning className="w-4 h-4 text-amber-400" />
            Register Complaint
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h2 className="text-base font-semibold text-navy-950 flex items-center gap-2">
              <Tag className="w-4 h-4 text-emerald-600" /> Active & Recent Offers
            </h2>
            <div className="space-y-3">
              {offers.map((o) => (
                <div key={o.id} className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-1">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-sm text-navy-950">{o.title}</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${o.active ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-200 text-slate-600'}`}>
                      {o.active ? `${o.discount_percent}% OFF` : 'Expired / Inactive'}
                    </span>
                  </div>
                  <p className="text-xs text-slate-700">{o.terms_text}</p>
                  <div className="text-[11px] text-slate-500">
                    Min Spend: PKR {o.min_spend_pkr.toLocaleString()} | Window: {o.start_date} to {o.end_date} | Valid Days: {o.valid_days_json?.join(', ') || 'All days'}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h2 className="text-base font-semibold text-navy-950">Merchant Policies & Products</h2>
            <div className="space-y-2">
              {policies.map((p) => (
                <div key={p.id} className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs space-y-1">
                  <div className="font-semibold text-navy-900">{p.title} ({p.policy_type})</div>
                  <ul className="list-disc list-inside text-slate-600 space-y-0.5">
                    {p.clauses_json.map((c, idx) => <li key={idx}>{c}</li>)}
                  </ul>
                </div>
              ))}
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 pt-2">
              {products.map((pr) => (
                <div key={pr.id} className="p-3 rounded-lg border border-slate-200 text-xs">
                  <div className="font-semibold text-navy-900 flex justify-between">
                    <span>{pr.name}</span>
                    <span>PKR {pr.price_pkr.toLocaleString()}</span>
                  </div>
                  <div className="text-slate-500 mt-0.5">{pr.category} {pr.excluded_from_discounts ? '• Excluded from discounts' : ''}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
            <h2 className="text-base font-semibold text-navy-950">Customer Reviews ({reviews.length})</h2>
            {currentUser?.role === 'customer' && (
              <form onSubmit={handleReviewSubmit} className="p-4 rounded-lg bg-slate-50 border border-slate-200 space-y-3">
                <div className="text-xs font-semibold text-navy-900">Submit a Review (as {currentUser.name})</div>
                <div className="flex flex-wrap gap-3">
                  <select
                    value={rating}
                    onChange={(e) => setRating(Number(e.target.value))}
                    className="text-xs border border-slate-300 rounded-lg px-2.5 py-1.5 bg-white"
                  >
                    {[5, 4, 3, 2, 1].map((r) => <option key={r} value={r}>{r} Stars</option>)}
                  </select>
                  <input
                    type="text"
                    value={txnId}
                    onChange={(e) => setTxnId(e.target.value)}
                    placeholder="Optional Transaction ID (for verified status)"
                    className="text-xs border border-slate-300 rounded-lg px-2.5 py-1.5 bg-white flex-1 min-w-[200px]"
                  />
                </div>
                <textarea
                  required
                  rows={2}
                  value={comment}
                  onChange={(e) => setComment(e.target.value)}
                  placeholder="Share your experience..."
                  className="w-full text-xs border border-slate-300 rounded-lg p-2.5 bg-white"
                />
                <div className="flex items-center justify-between">
                  <span className="text-xs text-emerald-700">{reviewMsg}</span>
                  <button type="submit" className="px-3.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-medium">
                    Post Review
                  </button>
                </div>
              </form>
            )}
            <div className="space-y-2.5">
              {reviews.map((r) => (
                <div key={r.id} className="p-3 rounded-lg border border-slate-100 bg-slate-50/50 space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="inline-flex items-center gap-1 text-xs font-semibold text-navy-900">
                      <Star className="w-3.5 h-3.5 text-amber-500 fill-amber-500" /> {r.overall_rating}/5
                    </span>
                    <StatusBadge value={r.state} />
                  </div>
                  <p className="text-xs text-slate-700">{r.comment}</p>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="space-y-6">
          <TrustScoreBreakdown data={trust_score} />
          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-2">
            <h3 className="text-sm font-semibold text-navy-950 flex items-center gap-1.5">
              <AlertCircle className="w-4 h-4 text-slate-500" /> Anonymized Complaint Stats
            </h3>
            <p className="text-xs text-slate-600">Total recorded cases: {complaint_stats.total_complaints}</p>
            <div className="space-y-1">
              {complaint_stats.by_category.map((c) => (
                <div key={c.category} className="flex justify-between text-xs text-slate-700">
                  <span>{c.category}</span>
                  <span className="font-semibold">{c.count}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
