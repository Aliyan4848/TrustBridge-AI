import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { MapPin, Search, ShieldCheck, Star, Tag } from 'lucide-react';
import { api } from '../api/client';
import { Merchant } from '../types';

const CATEGORIES = ['All', 'Restaurants', 'Clothing', 'Electronics', 'Online retail', 'Beauty and salons', 'Grocery stores'];

export const MerchantDirectoryPage: React.FC = () => {
  const [merchants, setMerchants] = useState<Merchant[]>([]);
  const [category, setCategory] = useState('All');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    setLoading(true);
    setError(false);
    let active = true;
    api
      .listMerchants({
        category: category === 'All' ? undefined : category,
        search: search.trim() || undefined,
      })
      .then((res) => { if (active) setMerchants(res.merchants); })
      .catch(() => { if (active) setError(true); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [category, search, retry]);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-navy-950">Merchant Trust Directory</h1>
          <p className="text-sm text-slate-600">
            Fictional merchants with explainable trust scores, verified reviews, and active offers.
          </p>
        </div>
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search merchants or categories..."
            className="w-full pl-9 pr-3 py-2 text-sm bg-white border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
          />
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        {CATEGORIES.map((cat) => (
          <button
            key={cat}
            onClick={() => setCategory(cat)}
            className={`px-3 py-1.5 rounded-full text-xs font-medium border transition ${
              category === cat
                ? 'bg-navy-900 text-white border-navy-900'
                : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-100'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-52 bg-white rounded-xl border border-slate-200 animate-pulse" />
          ))}
        </div>
      ) : error ? (
        <div role="alert" className="bg-white rounded-xl border border-amber-300 p-8 text-center text-sm text-slate-700">
          <p>Merchant data is temporarily unavailable. Please try again.</p>
          <button onClick={() => setRetry((count) => count + 1)} className="mt-3 rounded-lg bg-navy-900 px-4 py-2 font-semibold text-white">Try again</button>
        </div>
      ) : merchants.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
          No merchants match your filter.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {merchants.map((m) => (
            <Link
              key={m.id}
              to={`/merchants/${m.id}`}
              className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm hover:border-emerald-400 hover:shadow transition flex flex-col justify-between gap-4"
            >
              <div className="space-y-2">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="text-[11px] font-semibold uppercase tracking-wider text-emerald-700">
                      {m.category}
                    </span>
                    <h2 className="text-lg font-bold text-navy-950">{m.name}</h2>
                  </div>
                  <div className="text-right shrink-0">
                    <div className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-navy-950 text-white text-xs font-bold">
                      <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
                      {m.trust_score}
                    </div>
                    {m.insufficient_data && (
                      <div className="text-[10px] text-amber-700 font-medium mt-0.5">Low data</div>
                    )}
                  </div>
                </div>
                <p className="text-xs text-slate-500 flex items-center gap-1">
                  <MapPin className="w-3.5 h-3.5" />
                  {m.location}
                </p>
                <p className="text-xs text-slate-600 line-clamp-2">{m.description}</p>
              </div>

              <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-600">
                <span className="inline-flex items-center gap-1">
                  <Star className="w-3.5 h-3.5 text-amber-500 fill-amber-500" />
                  {m.avg_rating || '—'} ({m.verified_review_count} verified)
                </span>
                <span className="inline-flex items-center gap-1 text-emerald-700 font-medium">
                  <Tag className="w-3.5 h-3.5" />
                  {m.active_offer_count || 0} offers
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};
