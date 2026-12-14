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
| T007 | `feature/authentication` | Backend | Scaffold Django project (`config/`) with environment-based settings | [ ] |
| T008 | `feature/authentication` | Backend | Implement custom `User` model with `CUSTOMER` / `ADMIN` roles | [ ] |
| T009 | `feature/authentication` | Backend | Configure SimpleJWT authentication and token claims | [ ] |
| T010 | `feature/authentication` | Backend | Implement customer registration API with validation & audit log | [ ] |
| T011 | `feature/authentication` | Backend | Implement login, logout, and current-user (`/me`) endpoints | [ ] |
| T012 | `feature/authentication` | Backend | Implement local password reset request & confirm demo workflow | [ ] |
| T013 | `feature/authentication` | Security | Implement role-based DRF permission classes (`IsAdminRole`, `IsCustomerRole`) | [ ] |
| T014 | `feature/customer-dashboard` | Backend | Implement `Customer` profile model, serializer, and self-service API | [ ] |
| T015 | `feature/customer-dashboard` | Backend | Implement customer dashboard aggregation endpoint | [ ] |
| T016 | `feature/policy-management` | Backend | Implement `InsuranceCategory` model and read/admin APIs | [ ] |
| T017 | `feature/policy-management` | Backend | Implement `InsuranceProduct` model with coverage/exclusions/eligibility | [ ] |
| T018 | `feature/policy-management` | Backend | Implement product search, category filter, and comparison endpoint | [ ] |
| T019 | `feature/policy-management` | Backend | Implement `PolicyHolder` and `Policy` models with lifecycle states | [ ] |
| T020 | `feature/policy-management` | Backend | Implement policy purchase endpoint with eligibility & category metadata validation | [ ] |
| T021 | `feature/policy-management` | Backend | Implement policy renewal endpoint and renewal notification trigger | [ ] |
| T022 | `feature/premium-calculator` | Backend | Build Health insurance illustrative premium calculator formula | [ ] |
| T023 | `feature/premium-calculator` | Backend | Build Life insurance illustrative premium calculator formula | [ ] |
| T024 | `feature/premium-calculator` | Backend | Build Vehicle insurance illustrative premium calculator formula | [ ] |
| T025 | `feature/premium-calculator` | Backend | Build Property insurance illustrative premium calculator formula | [ ] |
| T026 | `feature/premium-calculator` | Backend | Persist `PremiumCalculation` history and expose quote API | [ ] |
| T027 | `feature/payment-management` | Backend | Implement `Payment` model with transaction & receipt references | [ ] |
| T028 | `feature/payment-management` | Backend | Implement cash-free simulated payment processor (success & failure simulation) | [ ] |
| T029 | `feature/payment-management` | Backend | Activate policy on payment success and emit payment/policy notifications | [ ] |
| T030 | `feature/payment-management` | Backend | Implement payment history and receipt download/detail endpoint | [ ] |
| T031 | `feature/claim-management` | Backend | Implement `Claim` model with 6 workflow statuses and unique reference | [ ] |
| T032 | `feature/claim-management` | Backend | Implement `ClaimDocument` model with extension/MIME/5MB validation | [ ] |
| T033 | `feature/claim-management` | Backend | Implement restricted document download endpoint (owner or admin only) | [ ] |
| T034 | `feature/claim-management` | Backend | Implement customer claim submission & tracking endpoints | [ ] |
| T035 | `feature/claim-management` | Backend | Implement admin claim review/approve/reject/settle workflow with remarks | [ ] |
| T036 | `feature/ai-risk-assessment` | AI/ML | Create synthetic underwriting dataset generator (`ai_engine/datasets/`) | [ ] |
| T037 | `feature/ai-risk-assessment` | AI/ML | Train local Risk Assessment regression/scoring pipeline | [ ] |
| T038 | `feature/ai-risk-assessment` | AI/ML | Implement explainable 0–100 risk score & factor attribution service | [ ] |
| T039 | `feature/ai-risk-assessment` | Backend | Persist `RiskAssessment` records and expose advisory API | [ ] |
| T040 | `feature/fraud-detection` | AI/ML | Create synthetic claims fraud dataset generator with anomaly patterns | [ ] |
| T041 | `feature/fraud-detection` | AI/ML | Train local anomaly/fraud detection model + rule-based baseline | [ ] |
| T042 | `feature/fraud-detection` | AI/ML | Generate explainable suspicious indicators & review recommendations | [ ] |
| T043 | `feature/fraud-detection` | Backend | Auto-run advisory fraud evaluation on claim submission and create `FraudAlert` | [ ] |
| T044 | `feature/fraud-detection` | Backend | Notify admins on high-severity fraud alerts and support alert resolution | [ ] |
| T045 | `feature/admin-dashboard` | Backend | Implement in-app `Notification` model, list, and mark-read endpoints | [ ] |
| T046 | `feature/admin-dashboard` | Backend | Implement `AuditLog` service and admin audit log query API | [ ] |
| T047 | `feature/admin-dashboard` | Backend | Implement admin analytics aggregation (KPIs, category breakdown, claim stats) | [ ] |
| T048 | `feature/admin-dashboard` | Backend | Implement CSV/JSON report generation endpoints for admins | [ ] |
| T049 | `feature/admin-dashboard` | Backend | Implement `PlatformRating` 1–10 model, stats aggregation, duplicate check, moderation | [ ] |
| T050 | `feature/policy-management` | Database | Create management command `seed_data` with 4 categories, 8+ products, demo users | [ ] |
| T051 | `feature/customer-dashboard` | Frontend | Initialize React app structure, router, Axios client with JWT refresh | [ ] |
| T052 | `feature/customer-dashboard` | Frontend | Build Navy/White/Teal FinTech design system CSS tokens & responsive grid | [ ] |
| T053 | `feature/customer-dashboard` | Frontend | Build `AuthContext` and role-based route guards (`CustomerRoute`, `AdminRoute`) | [ ] |
| T054 | `feature/authentication` | Frontend | Build Landing page with 4-category showcase, calculator CTA, and live ratings | [ ] |
| T055 | `feature/authentication` | Frontend | Build About page with architecture & illustrative disclaimer | [ ] |
| T056 | `feature/authentication` | Frontend | Build Login, Registration, and Local Password Reset Demo pages | [ ] |
| T057 | `feature/policy-management` | Frontend | Build Insurance Categories overview page | [ ] |
| T058 | `feature/policy-management` | Frontend | Build Policy Listing page with search, category filter, and compare tray | [ ] |
| T059 | `feature/policy-management` | Frontend | Build Side-by-Side Policy Comparison modal/panel | [ ] |
| T060 | `feature/policy-management` | Frontend | Build Policy Details page with coverage, exclusions, eligibility, and purchase flow | [ ] |
| T061 | `feature/customer-dashboard` | Frontend | Build Customer Dashboard with policy/claim KPIs and quick actions | [ ] |
| T062 | `feature/customer-dashboard` | Frontend | Build My Profile page (edit contact, DOB, address, emergency contact) | [ ] |
| T063 | `feature/policy-management` | Frontend | Build My Policies page with status badges, details, and renewal action | [ ] |
| T064 | `feature/premium-calculator` | Frontend | Build interactive Category-Specific Premium Calculator page with breakdown | [ ] |
| T065 | `feature/payment-management` | Frontend | Build Simulated Cash-Free Payment checkout modal (Success/Failure toggle) | [ ] |
| T066 | `feature/payment-management` | Frontend | Build Payment History page and printable Receipt modal | [ ] |
| T067 | `feature/claim-management` | Frontend | Build Submit Claim page with category checklist and file upload | [ ] |
| T068 | `feature/claim-management` | Frontend | Build Claim Tracking page with status timeline and uploaded evidence links | [ ] |
| T069 | `feature/customer-dashboard` | Frontend | Build Notifications center with unread badge and mark-all-read | [ ] |
| T070 | `feature/customer-dashboard` | Frontend | Build Genuine 1–10 Rating & Feedback widget with distribution chart | [ ] |
| T071 | `feature/admin-dashboard` | Frontend | Build Admin Dashboard with database-backed KPI cards and SVG/Chart visualizations | [ ] |
| T072 | `feature/admin-dashboard` | Frontend | Build Admin Customer Management table & detail drawer | [ ] |
| T073 | `feature/admin-dashboard` | Frontend | Build Admin Insurance Product Management (create, edit, deactivate) | [ ] |
| T074 | `feature/admin-dashboard` | Frontend | Build Admin Policy Management & status filter view | [ ] |
| T075 | `feature/admin-dashboard` | Frontend | Build Admin Claim Review workspace (evidence preview, approve/reject/settle) | [ ] |
| T076 | `feature/ai-risk-assessment` | Frontend | Build Admin AI Risk Assessment explorer with factor breakdown bars | [ ] |
| T077 | `feature/fraud-detection` | Frontend | Build Admin Fraud Alerts triage view with indicator badges & resolution notes | [ ] |
| T078 | `feature/admin-dashboard` | Frontend | Build Admin Payment Management & transaction filter table | [ ] |
| T079 | `feature/admin-dashboard` | Frontend | Build Admin Reports & CSV export page + Feedback Moderation tab | [ ] |
| T080 | `feature/admin-dashboard` | Frontend | Build Admin Audit Logs viewer with action & actor filters | [ ] |
| T081 | `feature/testing` | Testing | Write Pytest unit & integration tests for Auth & Role RBAC | [ ] |
| T082 | `feature/testing` | Testing | Write Pytest tests for Customer profile & Dashboard | [ ] |
| T083 | `feature/testing` | Testing | Write Pytest tests for Categories, Products, Purchase & Renewal | [ ] |
| T084 | `feature/testing` | Testing | Write Pytest tests for Premium Calculator (all 4 categories + boundaries) | [ ] |
| T085 | `feature/testing` | Testing | Write Pytest tests for Simulated Payments (success, failure, receipt) | [ ] |
| T086 | `feature/testing` | Testing | Write Pytest tests for Claims, Document validation & Admin review | [ ] |
| T087 | `feature/testing` | Testing | Write Pytest tests for AI Risk Assessment & Fraud Detection rules | [ ] |
| T088 | `feature/testing` | Testing | Write Pytest tests for Notifications, Audit Logs, Analytics & Ratings | [ ] |
| T089 | `feature/testing` | Testing | Create Postman API test collection & environment JSON | [ ] |
| T090 | `feature/testing` | Testing | Write Manual Test Plan & Execution Checklist across all modules | [ ] |
| T091 | `feature/testing` | Automation | Scaffold Java + Maven + TestNG + Selenium WebDriver project (`pom.xml`) | [ ] |
| T092 | `feature/testing` | Automation | Implement Selenium Page Object Model (BasePage, LoginPage, RegisterPage) | [ ] |
| T093 | `feature/testing` | Automation | Implement Selenium tests for Policy browsing, calculator & purchase | [ ] |
| T094 | `feature/testing` | Automation | Implement Selenium tests for Claim submission, tracking & Admin review | [ ] |
| T095 | `feature/testing` | Automation | Implement negative & boundary TestNG test cases + testng.xml suite | [ ] |
| T096 | `feature/documentation` | Docs | Write API Reference (`docs/API/API_REFERENCE.md`) | [ ] |
| T097 | `feature/documentation` | Docs | Write Installation, User, and Admin Guides (`docs/guides/`) | [ ] |
| T098 | `feature/documentation` | Docs | Write AI/ML Methodology & Testing Report (`docs/reports/`) | [ ] |
| T099 | `feature/documentation` | Security | Run security audit checklist (secrets, SQLi, upload validation, RBAC) | [ ] |
| T100 | `feature/documentation` | Release | Verify end-to-end local deployment, full test pass, and GitHub publish guide | [ ] |
