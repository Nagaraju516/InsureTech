# InsureTech API Test Collections (`testing/api/`)

Zero-API-key Postman v2.1 collections testing all internal InsureTech Django REST Framework endpoints (`http://127.0.0.1:8000/api`).

## Master End-to-End Collection
- `InsureTech.postman_collection.json` (with `InsureTech_Local.postman_environment.json`)

## Modular Domain Suites (`testing/api/collections/`)
1. `01_auth_registration_validation.json` – Registration 201, weak password 400, duplicate username 400
2. `02_auth_session_logout.json` – Login, `/auth/session-info/`, `/auth/logout/` refresh blacklisting
3. `03_rbac_security_guards.json` – 401 unauthenticated & 403 customer blocks on admin routes
4. `04_customer_profile_lifecycle.json` – Profile GET/PATCH, future DOB 400 rejection, dashboard KPIs
5. `05_insurance_catalog_compare.json` – 4 categories, VEHICLE filter, search, 2-product compare
6. `06_premium_calculator_boundaries.json` – Life/Vehicle/Property quotes & negative coverage 400 check
7. `07_simulated_payments_receipts.json` – Simulated FAILED/SUCCESS outcomes & cash-free receipts
8. `08_claims_workflow_transitions.json` – Claim list, timeline history, withdrawal & admin queue
9. `09_local_ai_risk_and_fraud.json` – 0–100 local risk evaluation, fraud rules, holdout model metrics
10. `10_ratings_feedback_moderation.json` – 1–10 submission, duplicate rejection, admin moderation
