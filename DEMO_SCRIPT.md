# TrustBridge AI — 2–3 Minute Hackathon Demo Script

## 0:00 – 0:25 | Problem & Solution
- **Problem:** Existing review platforms only collect star ratings. Customers get stuck when offers are unclear, and merchants suffer from unverified complaints or missing context.
- **Solution:** **TrustBridge AI** (*Beyond Reviews. Towards Resolution.*) is an impartial, tool-calling AI investigation platform built with Google Antigravity, Gemini 2.5 Flash on Vertex AI, FastAPI, and React.

## 0:25 – 0:50 | Merchant Directory & Deterministic Trust Score
- Open `/merchants` and click **Khyber Flame Kitchen**.
- Show the **Deterministic Trust Score Breakdown** (30% verified ratings, 30% resolution rate, 20% offer compliance, 10% response performance, 10% repeat-issue record).
- Highlight that pending/unverified complaints do **not** penalize merchants and the LLM never invents the numerical score.

## 0:50 – 1:35 | Flagship Scenario Part 1: "The Disputed 30% Discount"
- Open **TB-2026-001** (`/complaints/case-flagship-30`).
- Customer claims PKR 1,200 (30% of PKR 4,000) was not applied, but the receipt date is **unclear/smudged**.
- Click **Run AI Investigation**.
- Show the **Transparent AI Tool Execution Timeline**: Gemini calls `get_offer_terms`, `analyze_evidence`, `validate_offer_eligibility`, `identify_missing_evidence`, and `request_additional_evidence`.
- Show v1 Recommendation: **`Additional investigation`** (`Insufficient evidence`) — refuses to approve a refund without a verified date.

## 1:35 – 2:15 | Flagship Scenario Part 2: Counter-Evidence & Adaptive Reinvestigation
- Switch Demo Role to **MERCHANT** (`Khyber Flame Manager`).
- Submit verified POS transaction **`txn-flagship-sat`** (dated **Saturday, 2026-12-19**) and click **Submit Counter-Evidence & Trigger Reinvestigation**.
- Show **Adaptive Reinvestigation Comparison (v1 → v2)**:
  - **Before:** `Additional investigation` (date unclear).
  - **After:** `Complaint rejection` (`High` confidence).
  - **Quoted Offer Term:** *"This offer is valid Monday through Thursday only."*
  - **Unchanged Finding:** Minimum spend PKR 2,000 was met.

## 2:15 – 2:45 | Human Moderator Approval & Preventive Insights
- Switch Demo Role to **MODERATOR** (`Tariq Mahmood`).
- Approve/finalize the v2 recommendation with a documented reason.
- Open **Merchant Portal** to show the updated Trust Score and **Complaint Pattern Intelligence** preventive recommendations.
