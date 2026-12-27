# TrustBridge AI — Strict Zero-Personal-Cost Policy

## 1. Policy Summary

TrustBridge AI is built for **BuildSprint 2026** under a **strict zero-personal-cost** policy.
No personal credit/debit cards, paid subscriptions, paid APIs, paid UI kits, or uncontrolled cloud resources are used. The AI investigation agent uses the **Gemini Developer API (Google AI Studio)** Free Tier (`gemini-3.5-flash-lite`).

---

## 2. Service & Dependency Cost Verification

| Category | Selected Option | Pricing & Free-Tier Verification | Card Required? | Over-Quota Risk | Cloud Run Compatible? |
|---|---|---|---|---|---|
| **Frontend Framework** | React 18 + TypeScript + Vite | MIT / Open-source, \$0 | No | None | Yes (compiled static bundle served by FastAPI) |
| **Styling & Icons** | Tailwind CSS + Lucide React | MIT / ISC Open-source, \$0 | No | None | Yes |
| **Charts** | Recharts (or SVG/CSS deterministic bars) | MIT Open-source, \$0 | No | None | Yes |
| **Backend Framework** | Python + FastAPI + Pydantic + Uvicorn | MIT / BSD Open-source, \$0 | No | None | Yes (listens on `\$PORT`) |
| **Database (MVP)** | SQLite via abstract `StorageBackend` | Public domain / built into Python `sqlite3`, \$0 | No | None | Yes (ephemeral session-scoped demo mode; see Section 3) |
| **File Storage** | Local container `UPLOAD_DIR` (`/tmp/uploads`) | Built-in filesystem, \$0 | No | Bounded by `MAX_UPLOAD_MB` (5 MB) | Yes (ephemeral demo mode) |
| **OCR / Document Parsing** | Gemini 3.5 Flash-Lite Multimodal (Gemini Developer API) | Free Tier (\$0 input/output) | No personal card | Controlled by rate/token limits | Yes |
| **AI Agent & Reasoning** | Gemini 3.5 Flash-Lite via `google-genai` (`GEMINI_API_KEY`) | Free Tier (\$0 input/output) | No personal card | Controlled by bounded tool loops & token caps | Yes |
| **Hosting** | Google Cloud Run (`asia-south1`) | Covered by hackathon GCP credits (`min-instances=0`) | No personal card | Bounded concurrency & `max-instances=2` | Native |

---

## 3. Database Selection & Ephemeral Disclosure

- **Why not Firestore?** Firestore's free quota requires careful billing-account guardrails, and exceeding daily read/write/delete limits on a billed project draws down hackathon credits or could risk charges if misconfigured.
- **Why not Supabase Free?** Supabase Free projects pause after inactivity and require external account provisioning and secret management outside Google Cloud.
- **Selected Solution:** An **abstract storage interface** (`backend/app/db/interface.py`) implemented with **SQLite** (`backend/app/db/sqlite_store.py`).
  - Locally: persists in `backend/data/trustbridge.db`.
  - On Cloud Run: runs in `/tmp/trustbridge.db` as a **clearly disclosed ephemeral, session-scoped Demo Mode** pre-seeded with synthetic datasets and a one-click **Reset Demo Data** endpoint (`POST /api/demo/reset`).
  - **No false persistence claims:** The UI displays a persistent banner noting that the environment uses synthetic mock data in session-scoped demo storage.
  - Because the storage layer is abstract, a persistent PostgreSQL/Cloud SQL or Firestore backend can be swapped in later without changing business logic or agent tools.

---

## 4. AI Cost & Quota Controls

Implemented in `backend/app/config.py` and `backend/app/services/agent/orchestrator.py`:

- **Model:** `gemini-3.5-flash-lite` via the Gemini Developer API (Google AI Studio Free Tier: \$0 input/output for Standard and Batch; note that Free Tier prompts/outputs may be used by Google to improve products per Gemini API Terms, and synthetic mock data only is sent).
- **Deprecated Model Note:** `gemini-2.5-flash` is deprecated in Google AI Studio and unavailable for new selection; `gemini-3.5-flash-lite` is the current supported Flash-Lite model with Function Calling, Structured Outputs, and Multimodal (Image/PDF) support.
- **Rate Limits:** Standard Free Tier RPM/TPM/RPD limits vary by account and can be checked in Google AI Studio (`aistudio.google.com/rate-limit`).
- **Token Limits:** `max_output_tokens = 2048`, input prompt/evidence text truncated to safe bounds (`MAX_EVIDENCE_TEXT_CHARS = 8000`).
- **Bounded Tool Execution:** `MAX_TOOL_CALL_STEPS = 8` per investigation run to prevent infinite loops.
- **Retry Limits:** `MAX_GEMINI_RETRIES = 2` with exponential backoff only on transient errors.
- **Duplicate Request Prevention:** Per-complaint in-flight investigation lock prevents concurrent duplicate AI calls on double-clicks.
- **Deterministic First:** Trust Score calculation (`0–100`), offer date/minimum-spend/exclusion checks, duplicate fingerprint detection, and pattern statistics are computed **deterministically in Python** without spending AI tokens.
- **Graceful Quota Failure:** If `GEMINI_API_KEY` is missing, invalid, or Free Tier quota is exhausted, the backend returns HTTP `503` with a clear, redacted message (`"AI Investigation Service unavailable..."`) rather than falling back to any paid external provider.

---

## 5. Cloud Run Resource Guardrails

- Region: `asia-south1`
- Minimum instances: `0` (scales to zero when idle)
- Maximum instances: `2`
- Concurrency: `20`
- Memory: `512Mi`, CPU: `1`
- No external paid databases, queues, or load balancers created.
