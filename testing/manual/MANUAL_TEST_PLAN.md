# InsureTech Manual Test Plan & Execution Checklist

| Test ID | Module | Scenario | Steps | Expected Result | Type |
| :--- | :--- | :--- | :--- | :--- | :--- |
| MT-01 | Authentication | Customer Registration | Fill Register form with unique username, email, matching 8+ char password | Account created with `CUSTOMER` role, redirected to `/dashboard` | Positive |
| MT-02 | Authentication | Login Validation | Submit invalid password on `/login` | Clear validation error shown; no token issued | Negative |
| MT-03 | RBAC | Customer Blocked from Admin | Log in as customer and navigate to `/admin/dashboard` | Redirected to `/dashboard`; `/api/analytics/dashboard/` returns HTTP 403 | Security |
| MT-04 | Auth Demo | Local Password Reset | Request reset on `/reset-password`, copy local demo token, set new password | Password updated locally; new password works on `/login` | Positive |
| MT-05 | Catalog | Filter & Compare Policies | Filter by `VEHICLE`, select 2 plans, click **Compare Selected** | Side-by-side modal shows coverage, bounds, base rate, exclusions | Positive |
| MT-06 | Premiums | Category Calculator | Calculate Health, Life, Vehicle, Property quotes | Displays base premium, loadings, discounts, sample tax, final premium & disclaimer | Positive |
| MT-07 | Policies | Category Metadata Validation | Attempt Life purchase without nominee name | Form/API rejects request with nominee required validation | Negative |
| MT-08 | Payments | Simulated Failure & Success | Checkout pending policy with `FAILURE`, retry with `SUCCESS` | Failed attempt logged (`402`); success activates policy (`ACTIVE`) and creates receipt | Positive/Negative |
| MT-09 | Claims | Submit Claim & Upload Security | Attempt `.exe` upload, then submit valid `.pdf` claim | `.exe` rejected (`400`); `.pdf` accepted, advisory fraud score generated | Security |
| MT-10 | Claims | Restricted Document Download | Customer B requests Customer A's document URL | HTTP 403 Forbidden returned | Security |
| MT-11 | Admin | Claim Review Decision | Admin opens claim, inspects advisory alert, approves with remarks | Claim status updates to `Approved`, customer receives notification, audit log recorded | Positive |
| MT-12 | Ratings | 1–10 Feedback & Duplicate Check | Customer submits 9/10 rating, attempts second submission | First succeeds (`201`), second rejected (`400`) | Positive/Negative |
