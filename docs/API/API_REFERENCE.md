# InsureTech – Internal REST API Reference

**Base URL:** `http://127.0.0.1:8000/api`  
**OpenAPI / Swagger UI (Local):** `http://127.0.0.1:8000/api/docs/`  
**Authentication:** JWT Bearer (`Authorization: Bearer <access_token>`)

---

## 1. Authentication & Accounts (`/api/auth/`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/auth/health/` | Public | Backend health check (`?deep=true` checks DB connectivity) |
| `POST` | `/api/auth/register/` | Public | Register Customer account (validated username/email) + profile, returns JWT tokens |
| `POST` | `/api/auth/login/` | Public | Authenticate by username or email, returns JWT tokens |
| `POST` | `/api/auth/logout/` | Authenticated | Blacklist refresh token & record audit event |
| `POST` | `/api/auth/refresh/` | Public (Refresh token) | Rotate and refresh JWT access token |
| `GET` | `/api/auth/me/` | Authenticated | Current user summary (`role`, `customer_id`, etc.) |
| `GET` | `/api/auth/session-info/` | Authenticated | Session summary with active policies & unread alert counts |
| `POST` | `/api/auth/change-password/` | Authenticated | Verify current password & set new password |
| `POST` | `/api/auth/password-reset/request/` | Public | Local demo password reset token generator |
| `POST` | `/api/auth/password-reset/confirm/` | Public | Confirm local reset token & update password |

## 2. Customers (`/api/customers/`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` / `PATCH` | `/api/customers/me/` | Customer | View or update own profile (`phone`, `date_of_birth`, address, `occupation`, `emergency_contact`, `profile_completeness`, `missing_fields`) |
| `GET` | `/api/customers/dashboard/` | Customer | Live DB KPIs, recent policies, recent claims |
| `GET` | `/api/customers/` | Admin | Searchable customer directory (`?search=&city=&is_active=`) with policy/claim counts |
| `GET` / `PATCH` | `/api/customers/<id>/` | Admin | View or activate/deactivate customer account |

## 3. Insurance Catalog (`/api/insurance/`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/insurance/categories/` | Public | List active categories (`HEALTH`, `LIFE`, `VEHICLE`, `PROPERTY`) |
| `GET` | `/api/insurance/categories/<code_or_id>/` | Public | Retrieve single category details by code or ID |
| `GET` | `/api/insurance/products/` | Public | Search/filter products (`?category=HEALTH&search=...`) |
| `POST` | `/api/insurance/products/` | Admin | Create new insurance product |
| `GET` | `/api/insurance/products/<id>/` | Public | Detailed coverage, exclusions, and eligibility rules |
| `PATCH` / `PUT` | `/api/insurance/products/<id>/` | Admin | Update product details |
| `POST` | `/api/insurance/products/<id>/toggle-active/` | Admin | Activate or deactivate a product |
| `GET` | `/api/insurance/products/compare/?ids=1,2` | Public | Side-by-side comparison for 2–4 products |

## 4. Policies (`/api/policies/`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/policies/my/` | Customer | List customer's own policies (`?status=&category=`) |
| `POST` | `/api/policies/purchase/` | Customer | Purchase policy with category-specific validation & auto Risk Assessment |
| `GET` | `/api/policies/<id>/` | Owner / Admin | View single policy detail (`days_until_expiry`, `is_expiring_soon`) |
| `GET` | `/api/policies/<id>/certificate/` | Owner / Admin | Download branded Policy Schedule & Certificate PDF |
| `POST` | `/api/policies/<id>/cancel/` | Owner / Admin | Cancel `PENDING_PAYMENT` policy (or admin cancel any policy) |
| `POST` | `/api/policies/<id>/renew/` | Customer | Generate renewal quote and pending renewal invoice |
| `GET` | `/api/policies/admin/` | Admin | List/search all policies |
| `GET` | `/api/policies/admin/export-csv/` | Admin | Export filtered policies directly as CSV |
| `POST` | `/api/policies/admin/check-renewals/` | Admin | Mark expired policies & emit 30-day renewal reminders |
| `GET` / `PATCH` | `/api/policies/admin/<id>/` | Admin | Update policy status or dates |

## 5. Premium Calculator (`/api/premiums/`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/premiums/config/` | Public | Configurable sample tax rate (`INSURETECH_SAMPLE_TAX_RATE`), tier multipliers & disclaimer |
| `POST` | `/api/premiums/calculate/` | Public / Customer | Category-specific illustrative calculation + itemized breakdown |
| `POST` | `/api/premiums/compare-tiers/` | Public / Customer | Side-by-side quote comparison across BASIC, STANDARD, COMPREHENSIVE |
| `GET` | `/api/premiums/history/` | Customer | Customer's persisted calculation history |

## 6. Simulated Payments (`/api/payments/`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/payments/simulate/` | Customer | Cash-free simulation (`SUCCESS`, `FAILURE`, or `FAILED`); rejects real card fields |
| `GET` | `/api/payments/my/` | Customer | Customer payment history |
| `GET` | `/api/payments/<id>/receipt/` | Owner / Admin | Demonstration transaction receipt |
| `GET` | `/api/payments/<id>/receipt-pdf/` | Owner / Admin | Download Cash-Free Simulated Payment Receipt PDF |
| `GET` | `/api/payments/admin/` | Admin | Searchable payment ledger |
| `GET` | `/api/payments/admin/summary/` | Admin | Transaction totals, success rate %, and method breakdown |

## 7. Claims & Documents (`/api/claims/`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/claims/my/` | Customer | Track own claims & documents |
| `POST` | `/api/claims/submit/` | Customer | Submit claim (`multipart/form-data` or JSON); runs advisory fraud check |
| `GET` | `/api/claims/<id>/` | Owner / Admin | Retrieve claim details (`status_history` included) |
| `GET` | `/api/claims/<id>/timeline/` | Owner / Admin | Immutable timestamped claim transition history |
| `POST` | `/api/claims/<id>/withdraw/` | Customer | Withdraw a `Submitted` claim before review begins |
| `POST` | `/api/claims/<id>/documents/` | Customer | Upload additional evidence (`.pdf`, `.png`, `.jpg`, `.jpeg`, <= 5 MB) |
| `GET` | `/api/claims/documents/<doc_id>/download/` | Owner / Admin | Restricted authenticated file download |
| `GET` | `/api/claims/admin/` | Admin | Filterable claims queue with latest advisory fraud alert |
| `POST` | `/api/claims/admin/<id>/review/` | Admin | Human decision (`Under Review`, `Additional Information Required`, `Approved`, `Rejected`, `Settled`) |

## 8. Local AI/ML Intelligence (`/api/intelligence/`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/intelligence/risk/evaluate/` | Public / Auth | Run local underwriting risk model (0–100 score + factors) |
| `POST` | `/api/intelligence/risk/what-if/` | Public / Auth | Compare baseline vs mitigated risk factors locally |
| `GET` | `/api/intelligence/risk-assessments/` | Auth (scoped) | View persisted risk assessments |
| `GET` | `/api/intelligence/fraud-alerts/` | Admin | List advisory fraud alerts (`?status=&severity=`) |
| `GET` | `/api/intelligence/fraud-rules/` | Admin | Transparent catalog of local fraud rules and weights |
| `PATCH` | `/api/intelligence/fraud-alerts/<id>/` | Admin | Triage alert (`ACKNOWLEDGED`, `DISMISSED`, `ESCALATED`) |
| `POST` | `/api/intelligence/models/retrain/` | Admin | Retrain & evaluate local models on synthetic datasets |
| `GET` | `/api/intelligence/models/metrics/` | Admin | Return holdout evaluation metrics (MAE, RMSE, R2, F1, Accuracy) |

## 9. Notifications, Analytics, Reports & Ratings (`/api/notifications/`, `/api/analytics/`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/notifications/` | Authenticated | List in-app notifications (`?unread=true&type=POLICY\|PAYMENT\|CLAIM\|RENEWAL`) |
| `GET` | `/api/notifications/unread-count/` | Authenticated | Lightweight unread notification count |
| `POST` | `/api/notifications/<id>/read/` | Owner | Mark notification read |
| `POST` | `/api/notifications/read-all/` | Authenticated | Mark all notifications read |
| `GET` | `/api/analytics/dashboard/` | Admin | Live KPIs, category distribution, claim status breakdown, open alerts |
| `GET` | `/api/analytics/trends/` | Admin | Monthly payment/claim trends, fraud severity counts & AI metrics |
| `GET` | `/api/analytics/reports/?report_type=policies&export=csv` | Admin | JSON or CSV reports (`policies`, `claims`, `payments`, `fraud`) with formula-prefix escaping |
| `GET` | `/api/analytics/audit-logs/` | Admin | Query security & operational audit trail |
| `GET` / `POST` | `/api/analytics/ratings/` | Public GET / Auth POST | 1–10 ratings summary & submission (duplicate-protected) |
| `PATCH` | `/api/analytics/ratings/<id>/moderate/` | Admin | Hide/restore inappropriate feedback |
