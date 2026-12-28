# TrustBridge AI

**BuildSprint 2026 · Category 3 — AI Agents for Trust and Support · Aliyan Ahmed**

[Open the live app](https://trustbridge-ai-857068306575.asia-south1.run.app/) · [Try the 30% discount dispute](https://trustbridge-ai-857068306575.asia-south1.run.app/complaints/case-flagship-30) · [View backend test results](TEST_RESULTS.md)

TrustBridge AI helps resolve disputes between customers and merchants. It gathers the available evidence, checks a claim against the offer rules, and recommends an outcome for a **human moderator to review**. When new evidence arrives, the agent investigates again and explains what changed.

## What the platform does

1. **A customer submits a complaint** with details of the purchase and any supporting evidence.
2. **The AI investigates** by comparing the claim with receipts, offer terms, merchant policies and available transaction records.
3. **It identifies missing information** and requests more evidence when it cannot reach a reliable recommendation.
4. **The merchant can respond** with counter-evidence. The agent reevaluates the case and displays the previous and updated recommendations side by side.
5. **A human moderator decides** whether to approve, override or request further evidence. The demo does not issue real refunds.

The investigation timeline shows the tools and evidence behind each recommendation. Merchant trust scores and complaint patterns also help reveal recurring issues. All accounts, complaints and transactions in the demo are **synthetic**, and the role selector lets you explore the customer, merchant and moderator views.

## Live test — The disputed 30% discount

A customer paid **PKR 4,000** at Khyber Flame Kitchen and requested a **PKR 1,200** correction. The bill met the minimum spend, but the date was unreadable. The deciding question was whether the purchase happened on an eligible day.

> This offer is valid Monday through Thursday only. Minimum spend PKR 2,000. Excludes imported beverages.

*Source — synthetic offer `off-kf-30`, Weekday Feast 30% Off.*

**Observed on Google Cloud Run on December 27, 2026** · Case `TB-2026-001`

| Check | First investigation (v1) | After merchant evidence (v2) |
| --- | --- | --- |
| Purchase date | Unreadable on the receipt | Saturday, December 19, 2026, verified by POS |
| Eligibility | Could not verify the day | Outside the Monday–Thursday window |
| Recommendation | Request a dated receipt or transaction ID | Reject the discount claim |
| Confidence | Insufficient evidence | High |
| Case status | Awaiting Customer Evidence | Human Review |
| Tool calls shown | 7 | 7 |

**Result — the agent changed its recommendation as expected.** The browser test started with an existing v1 result. Submitting POS record `KFK-2026-8841` triggered a new investigation that took about 13 seconds. The app showed both recommendations, quoted the offer terms, and retained v2 after refresh. The test stopped at human review without finalizing the case.

**Moderator summary fix.** During the original test the summary kept the v1 text after v2 arrived. The form now uses the latest recommendation unless the moderator has edited the summary for that case. Run [the regression tests](frontend/tests/moderatorSummary.test.mjs) from the repository root with `node --test frontend/tests/moderatorSummary.test.mjs` (Node.js 24).

## Reproduce the scenario

1. Open the [live app](https://trustbridge-ai-857068306575.asia-south1.run.app/) as **Amina Tariq** and select **Try the discount dispute**. If the case is already at v2, use a fresh local instance to replay it. **Reset Demo Data** clears all demo complaints, investigations and trust scores on the instance.
2. Run the first investigation if needed. Inspect the receipt, offer terms and tool timeline. Look for a request to verify the purchase date.
3. Switch to **Khyber Flame Manager**. In **Merchant Response & Counter-Evidence**, keep the synthetic transaction ID `txn-flagship-sat` and submit the response.
4. Compare v1 and v2. The amount stayed the same. The verified Saturday date changed the outcome.
5. Select **Switch to Demo Moderator** to review, override or request more evidence. The demo never sends money or issues a real refund.

## How the investigation works

The FastAPI backend gives Gemini access to 12 tools. The timeline shows which tools ran, the records they returned and how long each step took.

| Purpose | Available tools |
| --- | --- |
| Gather evidence | `analyze_evidence`, `get_transaction_record`, `get_offer_terms`, `get_merchant_policy`, `get_merchant_profile` |
| Check claims | `validate_offer_eligibility`, `detect_duplicate_claim`, `search_similar_cases` |
| Handle uncertainty | `identify_missing_evidence`, `request_additional_evidence`, `escalate_case` |
| Calculate possible remedies | `calculate_resolution_options` |

The merchant dashboard highlights recurring complaint patterns. Python calculates a 0–100 trust score from verified ratings (30%), resolution rate (30%), offer compliance (20%), response performance (10%) and repeat-issue history (10%). An unverified pending complaint does not lower the score.

## Deployment and demo limits

- **Hosting** — Google Cloud Run serves the React frontend and FastAPI backend from one [container](Dockerfile).
- **AI provider** — The [backend](backend/app/services/agent/orchestrator.py) uses the Gemini Developer API with a server-side `GEMINI_API_KEY`. The [default model](backend/app/config.py) is `gemini-3.5-flash-lite`. This deployment does not use Vertex AI or Application Default Credentials.
- **Data** — All [seed records](backend/app/db/seed.py) are fictional. Use synthetic evidence only. SQLite data is local to the running container and can disappear on restart or differ between instances.
- **Access** — The role selector simulates customer, merchant and moderator accounts for the demo. It does not provide production authentication.

## Run locally

Use Python, Node.js and npm. Run the following commands in PowerShell from the repository root.

**Backend**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item ..\.env.example .env }
```

Set `GEMINI_API_KEY` in `backend/.env` for live investigations. Keep the key out of frontend code, commits, screenshots and logs. Start the API from the same directory.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8080 --reload
```

**Frontend** — Open a second terminal at the repository root.

```powershell
cd frontend
npm install
npm run dev
```

Open [localhost:5173](http://localhost:5173). Vite proxies `/api` to the backend on port 8080.

## Automated tests

The [recorded backend run](TEST_RESULTS.md) reports **14 passed, 0 failed**. These tests mock Gemini and cover eligibility, role restrictions, evidence uploads, the moderator decision and API failures. The live browser test above is separate.

From the `backend` directory, run:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Deploy to Cloud Run

Use a Google Cloud project with the required services enabled and an existing Secret Manager secret named `gemini-api-key`. Grant the Cloud Run service identity access to that secret. Run from the repository root with the intended project selected in the Google Cloud CLI.

```powershell
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
gcloud run deploy trustbridge-ai --source . --region asia-south1 --allow-unauthenticated --memory 512Mi --cpu 1 --concurrency 20 --min-instances 0 --max-instances 2 --set-secrets GEMINI_API_KEY=gemini-api-key:latest
```

## Technology and credits

- **Frontend** — React, TypeScript, Vite, Tailwind CSS and Lucide React
- **Backend** — Python, FastAPI, Pydantic, Uvicorn and SQLite
- **AI and testing** — Google Gen AI SDK, pytest and HTTPX

[Architecture](ARCHITECTURE.md) · [Cost policy](COST_POLICY.md) · [Demo script](DEMO_SCRIPT.md) · [Submission checklist](SUBMISSION_CHECKLIST.md)
