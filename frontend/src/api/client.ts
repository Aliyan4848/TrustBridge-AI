const API_BASE = '/api';

let currentDemoUserId = 'cust-01';

export function setDemoUserIdHeader(userId: string) {
  currentDemoUserId = userId;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers || {});
  headers.set('X-Demo-User-Id', currentDemoUserId);
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data as T;
}

export const api = {
  health: () => request<{ status: string; gemini_api_configured: boolean; storage_mode: string; gemini_model: string }>('/health'),
  users: () => request<{ users: import('../types').DemoUser[] }>('/users'),
  resetDemo: () => request<{ status: string; message: string }>('/demo/reset', { method: 'POST' }),

  listMerchants: (params?: { category?: string; search?: string }) => {
    const qs = new URLSearchParams();
    if (params?.category) qs.set('category', params.category);
    if (params?.search) qs.set('search', params.search);
    const q = qs.toString();
    return request<{ merchants: import('../types').Merchant[] }>(`/merchants${q ? `?${q}` : ''}`);
  },

  getMerchant: (id: string) =>
    request<{
      merchant: import('../types').Merchant;
      products: import('../types').Product[];
      offers: import('../types').Offer[];
      policies: { id: string; policy_type: string; title: string; clauses_json: string[]; max_claim_days: number }[];
      reviews: { id: string; user_id: string; overall_rating: number; quality_rating: number; comment: string; state: string; created_at: string }[];
      trust_score: import('../types').TrustScoreBreakdown;
      complaint_stats: { total_complaints: number; by_category: { category: string; count: number; percentage: number }[]; unresponded_count: number };
    }>(`/merchants/${id}`),

  getMerchantPatterns: (id: string) =>
    request<{
      merchant_id: string;
      total_complaints: number;
      by_category: { category: string; count: number; percentage: number; cases: string[] }[];
      by_day_of_week: { day: string; count: number }[];
      avg_amount_pkr: number;
      unresponded_count: number;
      recurring_issues: { category: string; count: number; cases: string[] }[];
      preventive_recommendations: string[];
      source_complaint_ids: string[];
    }>(`/merchants/${id}/patterns`),

  createReview: (payload: {
    merchant_id: string;
    product_id?: string;
    transaction_id?: string;
    overall_rating: number;
    quality_rating: number;
    comment: string;
  }) => request<{ review: unknown }>('/reviews', { method: 'POST', body: JSON.stringify(payload) }),

  listComplaints: (params?: { merchant_id?: string; user_id?: string; status?: string }) => {
    const qs = new URLSearchParams();
    if (params?.merchant_id) qs.set('merchant_id', params.merchant_id);
    if (params?.user_id) qs.set('user_id', params.user_id);
    if (params?.status) qs.set('status', params.status);
    const q = qs.toString();
    return request<{ complaints: import('../types').Complaint[] }>(`/complaints${q ? `?${q}` : ''}`);
  },

  createComplaint: (payload: {
    merchant_id: string;
    product_id?: string;
    offer_id?: string;
    transaction_id?: string;
    category: string;
    description: string;
    purchase_date?: string;
    amount_pkr: number;
    requested_resolution: string;
  }) => request<{ complaint: import('../types').Complaint }>('/complaints', { method: 'POST', body: JSON.stringify(payload) }),

  getComplaintDetail: (id: string) =>
    request<{
      complaint: import('../types').Complaint;
      merchant: import('../types').Merchant;
      customer: { id: string; name: string } | null;
      offer: import('../types').Offer | null;
      product: import('../types').Product | null;
      transaction: Record<string, unknown> | null;
      evidence: import('../types').EvidenceItem[];
      merchant_responses: import('../types').MerchantResponseItem[];
      investigation_runs: import('../types').InvestigationRun[];
      recommendations: import('../types').Recommendation[];
      moderator_decisions: import('../types').ModeratorDecisionItem[];
      audit_logs: import('../types').AuditLogItem[];
    }>(`/complaints/${id}`),

  uploadEvidence: (complaintId: string, formData: FormData) =>
    request<{ evidence: import('../types').EvidenceItem }>(`/complaints/${complaintId}/evidence`, {
      method: 'POST',
      body: formData,
    }),

  submitMerchantResponse: (
    complaintId: string,
    payload: {
      response_text: string;
      claim_responses: { claim: string; stance: string }[];
      proposed_resolution: string;
      transaction_id?: string;
      trigger_reinvestigation: boolean;
    }
  ) =>
    request<{ merchant_response: import('../types').MerchantResponseItem; reinvestigation?: unknown; reinvestigation_error?: string }>(
      `/complaints/${complaintId}/merchant-response`,
      { method: 'POST', body: JSON.stringify(payload) }
    ),

  investigateComplaint: (complaintId: string, triggerReason = 'manual_investigation') =>
    request<{ investigation_run_id: string; version: number; recommendation: import('../types').Recommendation; tool_logs: import('../types').ToolExecutionLog[] }>(
      `/complaints/${complaintId}/investigate?trigger_reason=${encodeURIComponent(triggerReason)}`,
      { method: 'POST' }
    ),

  submitModeratorDecision: (
    complaintId: string,
    payload: { action: string; final_resolution: string; reason: string }
  ) =>
    request<{ decision: import('../types').ModeratorDecisionItem; complaint: import('../types').Complaint }>(
      `/complaints/${complaintId}/moderator-decision`,
      { method: 'POST', body: JSON.stringify(payload) }
    ),
};
