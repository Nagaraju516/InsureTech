# Software Requirements Specification (SRS)
## InsureTech – Intelligent Insurance Management Platform

**Version:** 1.0  
**Date:** 2026-12-14  
**Status:** Baseline Approved for Implementation

---

## 1. Project Overview
InsureTech is an intermediate-level, full-stack web platform enabling customers to browse, compare, calculate premiums for, purchase, and renew insurance policies across four lines of business (**Health**, **Life**, **Vehicle**, **Property**), submit and track claims, receive notifications, and rate their experience. Administrators manage customers, products, policies, claims, simulated payments, audit logs, and advisory AI/ML risk and fraud alerts.

## 2. Problem Statement
Traditional insurance workflows are fragmented across disconnected policy lookup portals, opaque spreadsheets for premium estimation, manual claim intake, and delayed fraud triage. Small/mid-scale learners and teams lack a unified, self-contained, zero-cost reference platform demonstrating normalized relational modeling, role-based REST APIs, interactive FinTech UI/UX, local ML inference, and automated QA.

## 3. Objectives
- Centralize Health, Life, Vehicle, and Property policy lifecycle management.
- Provide transparent, illustrative category-specific premium calculators.
- Offer cash-free simulated payment processing with verifiable transaction receipts.
- Streamline claim submission, evidence upload, status tracking, and admin review.
- Deliver local, explainable AI/ML **Risk Assessment** and **Fraud Detection** as strictly advisory decision support.
- Enforce strict role-based security, audit logging, and automated testing (Django/Pytest + Selenium/TestNG/Maven).
- Operate 100% locally with zero external API keys or paid services.

## 4. Existing System vs. Proposed System
| Aspect | Existing / Fragmented Systems | Proposed InsureTech Platform |
| :--- | :--- | :--- |
| Policy Discovery | Static brochures, manual comparison | Filterable, searchable, side-by-side comparison UI |
| Premium Quotes | Opaque agent quotes | Transparent illustrative breakdown (base, loading/discounts, sample tax) |
| Claim Triage | Manual queue without risk context | Local ML + rule-based advisory fraud alerts & risk score |
| Payments | External gateways or manual logs | Safe cash-free local simulation with instant receipts |
| Audit & Compliance | Scattered logs | Database-backed `Audit_Logs` & in-app `Notifications` |

## 5. User Roles & Permissions
- **Public Visitor**: View landing page, about page, categories, policy catalog, policy details, public ratings summary, register, login, local password reset demo.
- **Customer (`CUSTOMER`)**: Manage own profile, calculate premiums, purchase/renew policies, simulate payments, view payment receipts, submit claims with documents, track claims, read notifications, submit 1–10 ratings (once per reviewable item). Blocked from all `/admin` endpoints and other customers' data.
- **Administrator (`ADMIN`)**: Full analytics dashboard, customer directory management, CRUD/deactivate insurance products, manage policies, review/approve/reject/settle claims with reasons, inspect AI risk assessments & fraud alerts, manage payments, moderate reviews, export reports, inspect audit logs.

## 6. Functional Requirements
1. **FR-01 Authentication**: Registration with validation, PBKDF2/Argon2 password hashing, JWT/Session auth, role-based permissions, local password-reset demonstration workflow.
2. **FR-02 Customer Management**: Profile (contact, address, DOB), customer dashboard, policy history.
3. **FR-03 Insurance Categories & Products**: Health, Life, Vehicle, Property; category-specific metadata, eligibility rules, coverage details, exclusions, search, filter, compare.
4. **FR-04 Policy Lifecycle**: Purchase from product, nominee/beneficiary/vehicle/property details, policy number generation, renewal, status tracking (`ACTIVE`, `EXPIRED`, `CANCELLED`, `PENDING`).
5. **FR-05 Premium Calculator**: Category-specific inputs -> base premium, age/risk loading, loyalty/tenure discounts, configurable sample tax -> persisted in `Premium_Calculations`.
6. **FR-06 Simulated Payments**: Cash-free checkout supporting `SUCCESS` and simulated `FAILURE`, unique transaction reference, receipt view, persisted in `Payments`.
7. **FR-07 Claim Management**: Claim submission against active policy, claim reference generation, document upload (type/size validated), workflow states (`Submitted`, `Under Review`, `Additional Information Required`, `Approved`, `Rejected`, `Settled`), admin decision with mandatory reason.
8. **FR-08 Local AI/ML Risk Assessment**: Computes 0–100 score, risk band (`Low`, `Moderate`, `High`, `Very High`), contributing factors, and explanation.
9. **FR-09 Local AI/ML Fraud Detection**: Evaluates unusual claim amounts, duplicate references, repeated/high-frequency claims, policy-claim inconsistencies, and Scikit-learn anomaly detection on synthetic claim history. Advisory only.
10. **FR-10 Notifications & Audit Logs**: In-app notifications for purchases, payments, claims, renewals, and admin fraud alerts; audit log entries for sensitive mutations.
11. **FR-11 Ratings & Feedback**: 1–10 scale, average rating, review count, distribution histogram, written feedback, duplicate prevention, admin moderation.

## 7. Non-Functional Requirements
- **Security**: No hardcoded secrets, ORM parameterized queries, CSRF/CORS discipline, strict upload validation (`.pdf`, `.png`, `.jpg`, `.jpeg`, max 5 MB), restricted document downloads, role checks on every protected API.
- **Usability**: Navy blue (`#0F1E3D`) & white FinTech theme with teal (`#0D9488`) accents, responsive desktop/tablet/mobile grids, loading/empty/error states.
- **Portability**: Runs locally on Windows and Linux with SQLite fallback or MySQL.
- **Maintainability**: Modular Django apps, service-layered React frontend, independent `ai_engine` module.

## 8. Known Limitations & Assumptions
- **Illustrative Formulas**: Premium and tax calculations are educational demonstrations.
- **Local Password Reset**: Uses a local demo token flow displayed/verified locally instead of an external SMTP server.
- **Simulated Payments**: No PCI/card numbers collected; transactions simulate gateway outcomes locally.
- **Synthetic ML Training Data**: Models train on synthetically generated policy/claim distributions.

## 9. Requirement Traceability Matrix (Sample Mapping)
| Req ID | Backend Module | Frontend Page / Component | Automated Verification |
| :--- | :--- | :--- | :--- |
| FR-01..02 | `accounts`, `customers` | `LoginPage`, `RegisterPage`, `ProfilePage` | `test_jwt_claims.py`, `test_customer_completeness.py` |
| FR-03..04 | `insurance`, `policies` | `CategoriesPage`, `PolicyListingPage`, `MyPoliciesPage` | `test_insurance_category_stats.py`, `test_policy_idor_guards.py` |
| FR-05 | `premiums` | `PremiumCalculatorPage` | `test_premium_config.py`, `test_premium_category_matrix.py` |
| FR-06 | `payments` | `PaymentModal`, `PaymentHistoryPage` | `test_payment_failed_choice.py`, `test_payment_receipt_idor.py` |
| FR-07 | `claims` | `SubmitClaimPage`, `ClaimTrackingPage`, `AdminClaimsPage` | `test_claim_upload_validation.py`, `test_claim_state_matrix.py` |
| FR-08..09 | `intelligence`, `ai_engine` | `AdminRiskAssessmentPage`, `AdminFraudAlertsPage` | `test_ai_risk_bands.py`, `test_ai_fraud_anomalies.py` |
| FR-10..11 | `notifications`, `analytics` | `NotificationsPage`, `RatingWidget`, `AdminDashboardPage` | `test_notifications_owner_guard.py`, `test_ratings_math_moderation.py` |
