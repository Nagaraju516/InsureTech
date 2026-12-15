# InsureTech – AI/ML Methodology, Testing Report & Security Audit

## 1. AI/ML Methodology (`ai_engine/`)

### Feature A: Local Underwriting Risk Assessment
- **Synthetic Training Data (`ai_engine/datasets/synthetic_generator.py`)**: Generates 800 deterministic records across `HEALTH`, `LIFE`, `VEHICLE`, and `PROPERTY` incorporating age, log-scaled coverage, policy duration, smoker status, pre-existing conditions, vehicle age, commercial usage, disaster zone, and occupation hazard.
- **Model Pipeline (`ai_engine/training/train_models.py` & `ai_engine/prediction/risk_assessor.py`)**:
  - Uses **Scikit-learn `RandomForestRegressor`** when `scikit-learn` is installed, with a **NumPy Ridge Regression** baseline trained on the same synthetic dataset for universal local portability (including 32-bit environments).
  - Produces a bounded **0–100 illustrative risk score**, categorized into `Low` (<30), `Moderate` (30–54.99), `High` (55–74.99), and `Very High` (>=75), paired with human-readable contributing factors.

### Feature B: Local Fraud Detection (Strictly Advisory)
- **Synthetic Claims Data**: Generates 800 claim feature vectors modeling normal claims alongside anomalous patterns (extreme claim-to-coverage ratio, early inception claims, high 30-day claim frequency, duplicate patterns, and date/limit inconsistencies).
- **Hybrid ML + Rule Engine (`ai_engine/fraud_detection/fraud_detector.py`)**:
  - **Transparent Rule Checks**: Flags `EXCEEDS_COVERAGE`, `UNUSUAL_HIGH_CLAIM_RATIO` (>=75%), `EARLY_CLAIM_AFTER_INCEPTION` (<=14 days), `HIGH_CLAIM_FREQUENCY_30D`, `REPEATED_CLAIMS_HISTORY`, `DUPLICATE_CLAIM_PATTERN`, and `POLICY_CLAIM_INCONSISTENCY`.
  - **Local ML Scoring**: Uses Scikit-learn `RandomForestClassifier` + `IsolationForest` (or NumPy Logistic Regression + Z-score anomaly distance fallback).
  - **Governance Guarantee**: `is_advisory = True`. Alerts never automatically approve or reject any claim.

### Calibration Thresholds & Diagnostic Helpers
| Component | Function | Threshold / Output Mapping |
| :--- | :--- | :--- |
| Risk Banding | `classify_risk_band(score)` | `Low` (`<30`), `Moderate` (`30–54.99`), `High` (`55–74.99`), `Very High` (`>=75`) |
| Fraud Severity | `classify_fraud_severity(score)` | `LOW` (`<25`), `MEDIUM` (`25–49.99`), `HIGH` (`50–74.99`), `CRITICAL` (`>=75`) |
| Dataset Diagnostics | `summarize_synthetic_datasets()` | Verifies category balance across `HEALTH`, `LIFE`, `VEHICLE`, `PROPERTY` and synthetic fraud prevalence (`20%`) |

---

## 2. Testing Summary

- **Automated Backend Suite (`backend/tests/`)**: Verified with `pytest` covering registration, JWT login, local password reset, RBAC enforcement, all 4 insurance categories, premium calculator boundaries, policy purchase/renewal, simulated payment success/failure + card rejection, claim submission + `.exe` upload rejection + restricted download authorization, AI risk & fraud scoring, duplicate rating prevention, admin moderation, CSV reports, and audit logs.
- **API Collection (`testing/api/`)**: Postman collection & environment covering end-to-end customer & admin flows.
- **Manual Testing (`testing/manual/MANUAL_TEST_PLAN.md`)**: 12 structured positive, negative, and security test cases.
- **UI Automation (`testing/automation/`)**: Maven + TestNG + Selenium WebDriver POM suite (`PublicAndAuthTests`, `PolicyClaimAndAdminTests`).

---

## 3. Security Audit Checklist

- [x] Zero external API keys or paid third-party credentials in source code.
- [x] Passwords hashed with Django PBKDF2-SHA256; strong password validators enabled.
- [x] JWT Bearer authentication with refresh rotation & token blacklisting on logout.
- [x] Strict role permissions (`IsAdminRole`, `IsCustomerRole`, `IsCustomerOwnerOrAdmin`).
- [x] SQL injection mitigated via parameterized Django ORM queries.
- [x] File uploads validated for extension (`.pdf`, `.png`, `.jpg`, `.jpeg`), MIME type, and <= 5 MB size; downloads gated behind authenticated ownership/admin endpoint.
- [x] Simulated payments explicitly reject real card fields (`card_number`, `cvv`, etc.).
- [x] Safe exception handler prevents stack trace leakage to API clients.
- [x] Immutable `AuditLog` records logins, product edits, purchases, payments, claims, fraud triage, and rating moderation.

---

## 4. Known Limitations & Future Enhancements

### Known Limitations
1. Premium formulas and sample tax rates are illustrative demonstrations, not actuarial insurer tariffs.
2. Local password reset returns a demonstration token locally rather than sending external emails.
3. AI models train on synthetic datasets rather than real historical insurer claims.
4. Frontend build (`vite build`) and Selenium Maven execution require Node.js (`npm`) and Apache Maven (`mvn`) on the developer workstation.

### Future Enhancements
1. Scheduled background policy expiry & renewal reminder cron jobs.
2. Multi-currency localization and configurable tax rules per jurisdiction.
3. Extended actuarial feature calibration and SHAP-style feature attribution plots.
4. Docker Compose orchestration pairing React, Django, and MySQL 8.
