export type UserRole = 'customer' | 'merchant' | 'moderator';

export interface DemoUser {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  merchant_id?: string | null;
}

export interface Offer {
  id: string;
  merchant_id: string;
  title: string;
  discount_percent: number;
  min_spend_pkr: number;
  valid_days_json: string[];
  start_date: string;
  end_date: string;
  excluded_categories_json: string[];
  excluded_product_ids_json: string[];
  terms_text: string;
  active: number;
}

export interface Product {
  id: string;
  merchant_id: string;
  name: string;
  category: string;
  price_pkr: number;
  excluded_from_discounts: number;
  description: string;
}

export interface Merchant {
  id: string;
  name: string;
  category: string;
  location: string;
  description: string;
  verified: number;
  trust_score: number;
  avg_rating: number;
  verified_review_count: number;
  resolution_rate: number;
  active_offer_count?: number;
  offers?: Offer[];
  insufficient_data?: boolean;
}

export interface TrustScoreBreakdown {
  merchant_id: string;
  overall_score: number;
  rating_component: number;
  resolution_component: number;
  offer_compliance_component: number;
  response_perf_component: number;
  repeat_issue_component: number;
  insufficient_data: boolean;
  verified_review_count: number;
  finalized_complaint_count: number;
  explanation: Record<string, { weight: string; raw_score: number; detail: string }>;
  limitations: string[];
}

export interface ToolExecutionLog {
  id: string;
  investigation_run_id: string;
  step_number: number;
  tool_name: string;
  status: string;
  evidence_source: string;
  input_summary: string;
  result_summary: string;
  duration_ms: number;
  created_at: string;
}

export interface InvestigationRun {
  id: string;
  complaint_id: string;
  version: number;
  trigger_reason: string;
  status: string;
  started_at: string;
  completed_at?: string;
  error_message?: string;
  tool_logs: ToolExecutionLog[];
}

export interface Recommendation {
  id: string;
  investigation_run_id: string;
  complaint_id: string;
  version: number;
  complaint_summary: string;
  customer_claims_json: string[];
  merchant_claims_json: string[];
  evidence_references_json: string[];
  verified_facts_json: string[];
  contradictions_json: string[];
  missing_information_json: string[];
  applicable_policy_references_json: string[];
  resolution_options_json: string[];
  recommended_resolution: string;
  recommended_amount_pkr: number;
  confidence_level: 'High' | 'Medium' | 'Low' | 'Insufficient evidence';
  confidence_explanation: string;
  escalation_required: number | boolean;
  human_approval_required: number | boolean;
  changes_from_previous_json: string[];
  unchanged_findings_json: string[];
  reason_for_change: string;
  created_at: string;
}

export interface Complaint {
  id: string;
  case_number: string;
  user_id: string;
  merchant_id: string;
  merchant_name?: string;
  product_id?: string | null;
  offer_id?: string | null;
  transaction_id?: string | null;
  category: string;
  description: string;
  purchase_date?: string | null;
  amount_pkr: number;
  requested_resolution: string;
  status: string;
  is_high_value: number;
  is_historical: number;
  created_at: string;
  updated_at: string;
  latest_recommendation?: Recommendation | null;
}

export interface EvidenceItem {
  id: string;
  complaint_id: string;
  uploaded_by_user_id: string;
  uploaded_by_role: string;
  evidence_type: string;
  filename: string;
  mime_type?: string;
  file_hash?: string;
  extracted_summary?: string;
  extracted_data_json: Record<string, unknown>;
  created_at: string;
}

export interface MerchantResponseItem {
  id: string;
  complaint_id: string;
  merchant_user_id: string;
  response_text: string;
  proposed_resolution: string;
  evidence_id?: string;
  created_at: string;
}

export interface ModeratorDecisionItem {
  id: string;
  complaint_id: string;
  recommendation_id?: string;
  moderator_id: string;
  action: string;
  final_resolution: string;
  reason: string;
  created_at: string;
}

export interface AuditLogItem {
  id: string;
  entity_type: string;
  entity_id: string;
  action: string;
  actor_id: string;
  actor_role: string;
  old_value?: string;
  new_value?: string;
  details?: string;
  created_at: string;
}
