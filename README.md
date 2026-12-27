# TrustBridge AI

> **Beyond Reviews. Towards Resolution.**  
> *BuildSprint 2026 (GDG Peshawar × Bogo Liv) — Category 3: AI Agents for Trust and Support*

TrustBridge AI is an impartial, evidence-based dispute resolution and merchant trust platform. Instead of leaving customers and merchants stuck with unverified star ratings, TrustBridge AI uses a **Gemini 3.5 Flash-Lite tool-calling agent via the Gemini Developer API (Google AI Studio)** to inspect receipts, verify exact offer terms and merchant policies, request missing evidence, adapt its decision when new counter-evidence arrives, and route final outcomes through human moderator approval.

---

## Core Capabilities

- **Tool-Calling AI Investigation Agent (`gemini-3.5-flash-lite` via Gemini Developer API):** Dynamically invokes 12 bounded tools (`get_offer_terms`, `get_merchant_policy`, `analyze_evidence`, `get_transaction_record`, `validate_offer_eligibility`, `detect_duplicate_claim`, `identify_missing_evidence`, `request_additional_evidence`, `calculate_resolution_options`, `search_similar_cases`, `escalate_case`, `get_merchant_profile`).
- **Transparent Observable Timeline:** Displays every tool call, evidence source, execution status, and latency without exposing hidden chain-of-thought.
- **Adaptive Reinvestigation:** Preserves v1 investigations, evaluates newly submitted merchant counter-evidence or customer receipts, and renders a side-by-side **Before vs. After** comparison (`changes_from_previous`, `unchanged_findings`, `reason_for_change`).
- **Human-in-the-Loop Governance:** Every financial or reputation recommendation requires explicit Moderator approval/override; no real money or external refunds are executed.
- **Deterministic Trust Score (0–100):** Weighted formula (30% verified ratings, 30% resolution rate, 20% offer compliance, 10% response performance, 10% repeat-issue free record) computed strictly in Python—never invented by an LLM.
- **Complaint Pattern Intelligence:** Computes recurring category/day-of-week statistics and actionable preventive recommendations from synthetic records.

---

## Technology Stack & Third-Party Credits

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Lucide React (`lucide-react`)
- **Backend:** Python, FastAPI, Pydantic, Uvicorn
- **AI:** Google Gen AI SDK (`google-genai`) calling `gemini-3.5-flash-lite` via the Gemini Developer API (`GEMINI_API_KEY` on server)
- **Storage:** SQLite via abstract `StorageBackend` (`backend/app/db/interface.py`) — session-scoped synthetic demo mode
- **Deployment:** Google Cloud Run (`asia-south1`) via multi-stage `Dockerfile`

---

## Synthetic Mock Data

All data is **100% synthetic** and auto-seeded on startup (`backend/app/db/seed.py`):
- 10 fictional merchants across 6 categories, 25 products, 30 offers, 15 fictional customers, 3 merchant accounts, 2 moderators, 40 synthetic transactions, 30 reviews, 20 historical complaints, and 5 active disputes—including the mandatory flagship scenario **"The Disputed 30% Discount"** (`TB-2026-001` / `case-flagship-30`).
- Use **Reset Demo Data** in the top banner (or `POST /api/demo/reset`) to restore the clean initial state at any time.

---

## Local Development Setup

### Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Copy .env.example to .env and set GEMINI_API_KEY=your-google-ai-studio-key
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

### Frontend
```powershell
cd frontend
npm install
npm run dev
```

### Running Tests
```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```
See [TEST_RESULTS.md](file:///d:/ALIYAN%20CODING/TrustBridge-AI/TEST_RESULTS.md) for the full test matrix (`14 passed, 0 failed`).

---

## Google Cloud Run Deployment (No Local Docker Required)

Cloud Build builds the multi-stage `Dockerfile` directly in Google Cloud. Pass `GEMINI_API_KEY` as a server-side secret or environment variable (never hard-code or commit it):

```bash
gcloud config set project YOUR_PROJECT_ID

gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com

gcloud run deploy trustbridge-ai \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1 \
  --concurrency 20 \
  --min-instances 0 \
  --max-instances 2 \
  --set-env-vars GEMINI_MODEL=gemini-3.5-flash-lite,GEMINI_API_KEY=YOUR_AI_STUDIO_API_KEY
```

---

## Documentation Index

- [ARCHITECTURE.md](file:///d:/ALIYAN%20CODING/TrustBridge-AI/ARCHITECTURE.md) — System architecture, agent workflow, schema, security model
- [COST_POLICY.md](file:///d:/ALIYAN%20CODING/TrustBridge-AI/COST_POLICY.md) — Strict zero-personal-cost verification & AI quota guardrails
- [TEST_RESULTS.md](file:///d:/ALIYAN%20CODING/TrustBridge-AI/TEST_RESULTS.md) — Automated test cases, results, and limitations
- [DEMO_SCRIPT.md](file:///d:/ALIYAN%20CODING/TrustBridge-AI/DEMO_SCRIPT.md) — 2–3 minute hackathon demo walkthrough
- [SUBMISSION_CHECKLIST.md](file:///d:/ALIYAN%20CODING/TrustBridge-AI/SUBMISSION_CHECKLIST.md) — BuildSprint 2026 submission checklist
