# TrustBridge AI — Test Results & Verification Log

All backend unit and integration tests were executed after the final backend edit using `pytest -v` (`Python 3.14.10`, `pytest 9.2.0`).

**Summary:** `14 passed, 0 failed` in `47.55s` (mocked Gemini Developer API `google-genai` client for deterministic CI; live Gemini execution requires `GEMINI_API_KEY` on the server).

| # | Test Case | Expected Behavior | Actual Result | Status |
|---|---|---|---|---|
| 1 | `test_valid_discount_offer` | Valid Tue purchase (PKR 2,200 >= 1,500) returns `eligible=True`, `expected_discount_pkr=440.0` | Returned `eligible=True`, `440.0` | **PASS** |
| 2 | `test_expired_offer` | Purchase after `2026-11-15` fails `expiry_date_range` | Failed `expiry_date_range`, `eligible=False` | **PASS** |
| 3 | `test_excluded_product` | Flagship smartphone (`p-09`) fails `product_exclusion` | Failed `product_exclusion`, `eligible=False` | **PASS** |
| 4 | `test_missing_receipt_date_indeterminate` | Unclear receipt date returns `indeterminate=True`, `eligible=False` | Returned `indeterminate=True`, `uncertain_reasons` populated | **PASS** |
| 5 | `test_honest_family_not_flagged_as_duplicate_fraud` | Shared household phone/address does not flag fraud | `has_duplicate_signal=False`, household note included | **PASS** |
| 6 | `test_unauthorized_moderator_action_rejected` | Customer calling `/moderator-decision` returns HTTP `403` | Returned `403 Forbidden` | **PASS** |
| 7 | `test_cross_merchant_response_rejected` | Merchant rep responding to another merchant's case returns `403` | Returned `403 Forbidden` | **PASS** |
| 8 | `test_invalid_file_upload_rejected` | `.exe` / mismatched MIME upload rejected with `400` | Returned `400 Bad Request` | **PASS** |
| 9 | `test_flagship_disputed_30_discount_lifecycle` | v1 requests date -> merchant submits Saturday POS -> v2 rejects quoting Mon–Thu -> moderator finalizes | Full v1 → counter-evidence → v2 diff → moderator approval passed | **PASS** |
| 10 | `test_gemini_unavailable_returns_graceful_503` | Gemini API quota/credential error returns HTTP `503` with safe message | Returned `503 Service Unavailable` | **PASS** |
| 11 | `test_missing_gemini_api_key_returns_503_without_secret_leak` | Missing `GEMINI_API_KEY` returns `503` and `/api/health` does not leak key | Returned `503` and `gemini_api_configured=False` | **PASS** |
| 12 | `test_valid_and_invalid_transitions` | `Submitted -> Investigating` succeeds; `Investigating -> Resolved` raises `InvalidStateTransitionError`; audit log written | Valid transition + error + audit log verified | **PASS** |
| 13 | `test_trust_score_bounds_and_insufficient_data` | Scores bounded `[0, 100]`; new merchant `m-10` shows `insufficient_data=True` | Bounds and `insufficient_data` verified | **PASS** |
| 14 | `test_unverified_pending_complaint_does_not_lower_score` | Pending unverified complaint does not count as finalized violation | Finalized count unchanged | **PASS** |

## Known Limitations & Honest Disclosures

1. **Live Gemini Developer API Integration:** Automated CI tests mock `_create_gemini_client` so they run offline at \$0 cost. Live `gemini-3.5-flash-lite` execution requires setting `GEMINI_API_KEY` in the server environment (`.env` locally or Secret Manager / env var on Cloud Run).
2. **Ephemeral Demo Storage:** On Cloud Run, SQLite runs in `/tmp/trustbridge_data/trustbridge.db` (session-scoped demo mode). Container restarts re-seed the synthetic dataset.
3. **Demo Role Switcher:** Uses `X-Demo-User-Id` header for hackathon demonstration convenience; not intended as production OAuth/JWT authentication.
