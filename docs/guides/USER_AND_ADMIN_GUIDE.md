# InsureTech – User & Administrator Guide

## Part A: Customer User Guide

1. **Register & Sign In**
   - Visit `/register` to create a customer account, or log in at `/login`.
   - Use `/reset-password` to test the local demonstration token-based password reset workflow.
2. **Browse & Compare Policies**
   - Open `/categories` to inspect Health, Life, Vehicle, and Property eligibility rules and claim requirements.
   - Open `/policies` to search, filter by category, and select 2–4 products for side-by-side comparison.
3. **Calculate Illustrative Premiums**
   - Open `/calculator`, pick a category (`HEALTH`, `LIFE`, `VEHICLE`, `PROPERTY`), enter your parameters, and inspect the itemized base premium, loadings, discounts, configurable sample tax, and final illustrative premium.
4. **Purchase & Activate Policies (Simulated Payment)**
   - On `/policies/:id`, enter category-specific details (e.g., nominee for Life, registration for Vehicle, address & value for Property).
   - Complete checkout in the **Cash-Free Simulated Payment Gateway** (test either Success or Failure). Upon Success, your policy becomes `ACTIVE` and a printable receipt is issued in `/payments`.
5. **Submit & Track Claims**
   - Go to `/submit-claim`, select an `ACTIVE` policy, enter incident details, and attach `.pdf`/`.png`/`.jpg` evidence (up to 5 MB).
   - Track status transitions (`Submitted` -> `Under Review` -> `Additional Information Required` -> `Approved` / `Rejected` -> `Settled`) in `/claims` and download/add documents.
6. **Notifications & Genuine 1–10 Ratings**
   - Check `/notifications` for policy, payment, renewal, and claim alerts.
   - Submit an honest 1–10 rating and feedback from `/dashboard` (duplicate submissions per item are automatically prevented).

---

## Part B: Administrator Guide

1. **Analytics Dashboard (`/admin/dashboard`)**
   - Monitor live database counts: customers, active/expired/pending policies, pending/approved/rejected claims, simulated payment totals, category distribution chart, claim pipeline chart, and recent suspicious claim alerts.
2. **Customer & Product Management (`/admin/customers`, `/admin/products`)**
   - Search customers and activate/deactivate accounts.
   - Create new insurance products across all four categories or toggle active status.
3. **Claim Review & Human Decision Governance (`/admin/claims`)**
   - Inspect uploaded claim documents via authenticated download and view the advisory Fraud Alert score/indicators.
   - Record final human decisions (`Approved`, `Rejected`, `Settled`, `Additional Information Required`) with mandatory remarks. AI never auto-approves or auto-rejects claims.
4. **AI Risk Engine & Fraud Alerts (`/admin/risk-assessments`, `/admin/fraud-alerts`)**
   - Run ad-hoc underwriting risk simulations, triage fraud alerts (`OPEN`, `ACKNOWLEDGED`, `ESCALATED`, `DISMISSED`) with investigator notes, or retrain local AI models.
5. **Reports, Moderation & Audit Logs (`/admin/reports`, `/admin/audit-logs`)**
   - Preview and export CSV reports (`policies`, `claims`, `payments`, `fraud`).
   - Moderate inappropriate customer ratings and audit every sensitive platform action.

---

## Part C: Troubleshooting & Operational Tips
- **Claim Withdrawal**: Customers can withdraw a claim only while its status is `Submitted`; once an Admin moves it to `Under Review`, withdrawal is disabled.
- **Profile Completeness**: Complete Phone, Date of Birth, Address, Occupation, and Emergency Contact in `/profile` to reach 100% profile completeness.
- **Duplicate Ratings Prevention**: Each authenticated user may submit one 1–10 rating per reviewable item (`PLATFORM`, product, etc.); repeat submissions return `400 Bad Request`.
- **CSV Formula Neutralization**: Exported CSV reports escape leading spreadsheet formula prefixes (`=`, `+`, `-`, `@`) cleanly.
