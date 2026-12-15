# InsureTech – 100-Task Engineering Backlog & GitHub Activity Checklist

This backlog tracks 100 granular, independently reviewable tasks distributed across Architecture, Backend, Frontend, Database, AI/ML, Testing, Security, and Documentation, mapped to feature branches and PRs targeting `develop`.

| ID | Branch | Area | Task | Status |
| :--- | :--- | :--- | :--- | :--- |
| T001 | `feature/documentation` | Docs | Create SRS document and project scope | [x] |
| T002 | `feature/documentation` | Docs | Author system architecture & UI/UX guidelines | [x] |
| T003 | `feature/documentation` | Docs | Create Mermaid ER, Use Case, and Data Flow diagrams | [x] |
| T004 | `feature/documentation` | Repo | Initialize Git repository, `.gitignore`, `LICENSE`, `CONTRIBUTING.md` | [x] |
| T005 | `feature/documentation` | Repo | Configure `.github` PR template, issue templates, and CI workflow | [x] |
| T006 | `feature/documentation` | Database | Author normalized SQL schema (`schema.sql`) and DB design doc | [x] |
| T007 | `feature/authentication` | Backend | Scaffold Django project (`config/`) with environment-based settings | [x] |
| T008 | `feature/authentication` | Backend | Implement custom `User` model with `CUSTOMER` / `ADMIN` roles | [x] |
| T009 | `feature/authentication` | Backend | Configure SimpleJWT authentication and token claims | [x] |
| T010 | `feature/authentication` | Backend | Implement customer registration API with validation & audit log | [x] |
| T011 | `feature/authentication` | Backend | Implement login, logout, and current-user (`/me`) endpoints | [x] |
| T012 | `feature/authentication` | Backend | Implement local password reset request & confirm demo workflow | [x] |
| T013 | `feature/authentication` | Security | Implement role-based DRF permission classes (`IsAdminRole`, `IsCustomerRole`) | [x] |
| T014 | `feature/customer-dashboard` | Backend | Implement `Customer` profile model, serializer, and self-service API | [x] |
| T015 | `feature/customer-dashboard` | Backend | Implement customer dashboard aggregation endpoint | [x] |
| T016 | `feature/policy-management` | Backend | Implement `InsuranceCategory` model and read/admin APIs | [x] |
| T017 | `feature/policy-management` | Backend | Implement `InsuranceProduct` model with coverage/exclusions/eligibility | [x] |
| T018 | `feature/policy-management` | Backend | Implement product search, category filter, and comparison endpoint | [x] |
| T019 | `feature/policy-management` | Backend | Implement `PolicyHolder` and `Policy` models with lifecycle states | [x] |
| T020 | `feature/policy-management` | Backend | Implement policy purchase endpoint with eligibility & category metadata validation | [x] |
| T021 | `feature/policy-management` | Backend | Implement policy renewal endpoint and renewal notification trigger | [x] |
| T022 | `feature/premium-calculator` | Backend | Build Health insurance illustrative premium calculator formula | [x] |
| T023 | `feature/premium-calculator` | Backend | Build Life insurance illustrative premium calculator formula | [x] |
| T024 | `feature/premium-calculator` | Backend | Build Vehicle insurance illustrative premium calculator formula | [x] |
| T025 | `feature/premium-calculator` | Backend | Build Property insurance illustrative premium calculator formula | [x] |
| T026 | `feature/premium-calculator` | Backend | Persist `PremiumCalculation` history and expose quote API | [x] |
| T027 | `feature/payment-management` | Backend | Implement `Payment` model with transaction & receipt references | [x] |
| T028 | `feature/payment-management` | Backend | Implement cash-free simulated payment processor (success & failure simulation) | [x] |
| T029 | `feature/payment-management` | Backend | Activate policy on payment success and emit payment/policy notifications | [x] |
| T030 | `feature/payment-management` | Backend | Implement payment history and receipt download/detail endpoint | [x] |
| T031 | `feature/claim-management` | Backend | Implement `Claim` model with 6 workflow statuses and unique reference | [x] |
| T032 | `feature/claim-management` | Backend | Implement `ClaimDocument` model with extension/MIME/5MB validation | [x] |
| T033 | `feature/claim-management` | Backend | Implement restricted document download endpoint (owner or admin only) | [x] |
| T034 | `feature/claim-management` | Backend | Implement customer claim submission & tracking endpoints | [x] |
| T035 | `feature/claim-management` | Backend | Implement admin claim review/approve/reject/settle workflow with remarks | [x] |
| T036 | `feature/ai-risk-assessment` | AI/ML | Create synthetic underwriting dataset generator (`ai_engine/datasets/`) | [x] |
| T037 | `feature/ai-risk-assessment` | AI/ML | Train local Risk Assessment regression/scoring pipeline | [x] |
| T038 | `feature/ai-risk-assessment` | AI/ML | Implement explainable 0–100 risk score & factor attribution service | [x] |
| T039 | `feature/ai-risk-assessment` | Backend | Persist `RiskAssessment` records and expose advisory API | [x] |
| T040 | `feature/fraud-detection` | AI/ML | Create synthetic claims fraud dataset generator with anomaly patterns | [x] |
| T041 | `feature/fraud-detection` | AI/ML | Train local anomaly/fraud detection model + rule-based baseline | [x] |
| T042 | `feature/fraud-detection` | AI/ML | Generate explainable suspicious indicators & review recommendations | [x] |
| T043 | `feature/fraud-detection` | Backend | Auto-run advisory fraud evaluation on claim submission and create `FraudAlert` | [x] |
| T044 | `feature/fraud-detection` | Backend | Notify admins on high-severity fraud alerts and support alert resolution | [x] |
| T045 | `feature/admin-dashboard` | Backend | Implement in-app `Notification` model, list, and mark-read endpoints | [x] |
| T046 | `feature/admin-dashboard` | Backend | Implement `AuditLog` service and admin audit log query API | [x] |
| T047 | `feature/admin-dashboard` | Backend | Implement admin analytics aggregation (KPIs, category breakdown, claim stats) | [x] |
| T048 | `feature/admin-dashboard` | Backend | Implement CSV/JSON report generation endpoints for admins | [x] |
| T049 | `feature/admin-dashboard` | Backend | Implement `PlatformRating` 1–10 model, stats aggregation, duplicate check, moderation | [x] |
| T050 | `feature/policy-management` | Database | Create management command `seed_data` with 4 categories, 8+ products, demo users | [x] |
| T051 | `feature/customer-dashboard` | Frontend | Initialize React app structure, router, Axios client with JWT refresh | [x] |
| T052 | `feature/customer-dashboard` | Frontend | Build Navy/White/Teal FinTech design system CSS tokens & responsive grid | [x] |
| T053 | `feature/customer-dashboard` | Frontend | Build `AuthContext` and role-based route guards (`CustomerRoute`, `AdminRoute`) | [x] |
| T054 | `feature/authentication` | Frontend | Build Landing page with 4-category showcase, calculator CTA, and live ratings | [x] |
| T055 | `feature/authentication` | Frontend | Build About page with architecture & illustrative disclaimer | [x] |
| T056 | `feature/authentication` | Frontend | Build Login, Registration, and Local Password Reset Demo pages | [x] |
| T057 | `feature/policy-management` | Frontend | Build Insurance Categories overview page | [x] |
| T058 | `feature/policy-management` | Frontend | Build Policy Listing page with search, category filter, and compare tray | [x] |
| T059 | `feature/policy-management` | Frontend | Build Side-by-Side Policy Comparison modal/panel | [x] |
| T060 | `feature/policy-management` | Frontend | Build Policy Details page with coverage, exclusions, eligibility, and purchase flow | [x] |
| T061 | `feature/customer-dashboard` | Frontend | Build Customer Dashboard with policy/claim KPIs and quick actions | [x] |
| T062 | `feature/customer-dashboard` | Frontend | Build My Profile page (edit contact, DOB, address, emergency contact) | [x] |
| T063 | `feature/policy-management` | Frontend | Build My Policies page with status badges, details, and renewal action | [x] |
| T064 | `feature/premium-calculator` | Frontend | Build interactive Category-Specific Premium Calculator page with breakdown | [x] |
| T065 | `feature/payment-management` | Frontend | Build Simulated Cash-Free Payment checkout modal (Success/Failure toggle) | [x] |
| T066 | `feature/payment-management` | Frontend | Build Payment History page and printable Receipt modal | [x] |
| T067 | `feature/claim-management` | Frontend | Build Submit Claim page with category checklist and file upload | [x] |
| T068 | `feature/claim-management` | Frontend | Build Claim Tracking page with status timeline and uploaded evidence links | [x] |
| T069 | `feature/customer-dashboard` | Frontend | Build Notifications center with unread badge and mark-all-read | [x] |
| T070 | `feature/customer-dashboard` | Frontend | Build Genuine 1–10 Rating & Feedback widget with distribution chart | [x] |
| T071 | `feature/admin-dashboard` | Frontend | Build Admin Dashboard with database-backed KPI cards and SVG/Chart visualizations | [x] |
| T072 | `feature/admin-dashboard` | Frontend | Build Admin Customer Management table & detail drawer | [x] |
| T073 | `feature/admin-dashboard` | Frontend | Build Admin Insurance Product Management (create, edit, deactivate) | [x] |
| T074 | `feature/admin-dashboard` | Frontend | Build Admin Policy Management & status filter view | [x] |
| T075 | `feature/admin-dashboard` | Frontend | Build Admin Claim Review workspace (evidence preview, approve/reject/settle) | [x] |
| T076 | `feature/ai-risk-assessment` | Frontend | Build Admin AI Risk Assessment explorer with factor breakdown bars | [x] |
| T077 | `feature/fraud-detection` | Frontend | Build Admin Fraud Alerts triage view with indicator badges & resolution notes | [x] |
| T078 | `feature/admin-dashboard` | Frontend | Build Admin Payment Management & transaction filter table | [x] |
| T079 | `feature/admin-dashboard` | Frontend | Build Admin Reports & CSV export page + Feedback Moderation tab | [x] |
| T080 | `feature/admin-dashboard` | Frontend | Build Admin Audit Logs viewer with action & actor filters | [x] |
| T081 | `feature/testing` | Testing | Write Pytest unit & integration tests for Auth & Role RBAC | [x] |
| T082 | `feature/testing` | Testing | Write Pytest tests for Customer profile & Dashboard | [x] |
| T083 | `feature/testing` | Testing | Write Pytest tests for Categories, Products, Purchase & Renewal | [x] |
| T084 | `feature/testing` | Testing | Write Pytest tests for Premium Calculator (all 4 categories + boundaries) | [x] |
| T085 | `feature/testing` | Testing | Write Pytest tests for Simulated Payments (success, failure, receipt) | [x] |
| T086 | `feature/testing` | Testing | Write Pytest tests for Claims, Document validation & Admin review | [x] |
| T087 | `feature/testing` | Testing | Write Pytest tests for AI Risk Assessment & Fraud Detection rules | [x] |
| T088 | `feature/testing` | Testing | Write Pytest tests for Notifications, Audit Logs, Analytics & Ratings | [x] |
| T089 | `feature/testing` | Testing | Create Postman API test collection & environment JSON | [x] |
| T090 | `feature/testing` | Testing | Write Manual Test Plan & Execution Checklist across all modules | [x] |
| T091 | `feature/testing` | Automation | Scaffold Java + Maven + TestNG + Selenium WebDriver project (`pom.xml`) | [x] |
| T092 | `feature/testing` | Automation | Implement Selenium Page Object Model (`BaseTest`, `LoginPage`, `PolicyCatalogPage`) | [x] |
| T093 | `feature/testing` | Automation | Implement Selenium tests for Policy browsing, calculator & purchase | [x] |
| T094 | `feature/testing` | Automation | Implement Selenium tests for Claim submission, tracking & Admin review | [x] |
| T095 | `feature/testing` | Automation | Implement negative & boundary TestNG test cases + `testng.xml` suite | [x] |
| T096 | `feature/documentation` | Docs | Write API Reference (`docs/API/API_REFERENCE.md`) | [x] |
| T097 | `feature/documentation` | Docs | Write Installation, User, and Admin Guides (`docs/guides/`) | [x] |
| T098 | `feature/documentation` | Docs | Write AI/ML Methodology & Testing Report (`docs/reports/`) | [x] |
| T099 | `feature/documentation` | Security | Run security audit checklist (secrets, SQLi, upload validation, RBAC) | [x] |
| T100 | `docs/test-execution-and-backlog-sync` | Release | Verify Vite production build (`1681` modules) & full `pytest` regression (`89/89` passed) and release via PRs | [x] |
