# TrustBridge AI — System Architecture

## 1. High-Level Architecture

TrustBridge AI is packaged as a **single deployable Cloud Run service** combining a React + TypeScript SPA with a Python FastAPI backend:

```
Browser (Customer / Merchant / Moderator Demo Switcher)
   │
   ▼  HTTPS (REST + Multipart Uploads)
FastAPI Backend (backend/app/main.py)
   ├── Static SPA Server (compiled Vite bundle in backend/static)
   ├── Security Middleware (Rate Limiter, MIME/Magic Upload Validator, Role Auth)
   ├── Deterministic Engines
   │     ├── Dispute State Machine & Audit Logger (state_machine.py)
   │     ├── Trust Score Engine 0–100 (trust_score.py)
   │     └── Complaint Pattern Analytics (patterns.py)
   ├── AI Investigation Orchestrator (services/agent/orchestrator.py)
   │     ├── Gemini 3.5 Flash-Lite via Gemini Developer API (google-genai + GEMINI_API_KEY)
   │     ├── Native Function Calling (12 bounded tools in tools.py)
   │     └── Structured JSON Output (AgentDecisionOutput)
   └── Abstract StorageBackend (db/interface.py)
         └── SQLiteStorage (db/sqlite_store.py) — Session-Scoped Demo Mode
```

---

## 2. AI Agent Workflow & Adaptive Reinvestigation

1. **Initial Investigation (v1):**
   - Triggered when a customer submits a complaint or clicks **Run AI Investigation**.
   - Transitions case `Submitted` → `Investigating`.
   - Gemini inspects `<UNTRUSTED_DATA>`-delimited complaint text and dynamically invokes tools (e.g., `get_offer_terms`, `analyze_evidence`, `validate_offer_eligibility`, `identify_missing_evidence`, `detect_duplicate_claim`).
   - Every tool call is logged to `tool_execution_logs` with step number, source, duration, and summary.
   - If critical information (such as receipt date) is missing/unclear, the agent refuses to approve a refund, recommends `Additional investigation`, calls `request_additional_evidence`, and transitions the case to `Awaiting Customer Evidence`.

2. **Adaptive Reinvestigation (v2+):**
   - Triggered when a merchant submits counter-evidence (e.g., a verified POS transaction record) or when new evidence is uploaded.
   - Transitions case → `Reinvestigating`.
   - Preserves v1 `InvestigationRun` and `Recommendation` untouched in history.
   - Passes `previous_recommendation` + newly arrived evidence to Gemini.
   - Gemini re-runs `validate_offer_eligibility` deterministically, identifies contradictions (e.g., Saturday purchase vs. Monday–Thursday offer rule), quotes exact offer terms, and outputs `changes_from_previous`, `unchanged_findings`, and `reason_for_change`.
   - Routes case to `Human Review` for mandatory moderator sign-off.

---

## 3. Database Design

Implemented via `StorageBackend` (`backend/app/db/interface.py`) and `SQLiteStorage` (`backend/app/db/sqlite_store.py`) with 17 tables:
`users`, `merchants`, `products`, `offers`, `merchant_policies`, `transactions`, `reviews`, `complaints`, `complaint_claims`, `evidence`, `merchant_responses`, `investigation_runs`, `tool_execution_logs`, `recommendations`, `moderator_decisions`, `trust_score_records`, `audit_logs`.

---

## 4. Security Model

- **Server-Side Role Enforcement:** `require_roles(...)` validates `X-Demo-User-Id` against the server-side user table; customers cannot call `/moderator-decision`, and merchants cannot respond to other merchants' complaints.
- **Prompt Injection Defense:** Customer descriptions, merchant responses, and extracted OCR text are wrapped in `<UNTRUSTED_DATA>` delimiters; system instructions forbid executing any directives inside untrusted data.
- **Upload Validation:** Only `PNG`, `JPEG`, `WEBP`, `PDF`, and `TXT` up to 5 MB are accepted, verified by both MIME type and binary magic bytes, stored under sanitized UUID filenames, and hashed with SHA-256.
- **No Automated Financial Execution:** All refund/discount outcomes are simulated recommendations requiring explicit human moderator approval.
