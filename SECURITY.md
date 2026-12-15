# Security Policy – InsureTech

## Local-Only & Zero-External-API-Key Guarantee
- InsureTech requires **zero external API keys**, zero paid cloud AI services, and zero external payment gateways.
- All configuration secrets (such as `DJANGO_SECRET_KEY` and MySQL passwords) load from environment variables (`backend/.env`), which is excluded via `.gitignore`.

## Core Security Controls
1. **Authentication & Passwords**: PBKDF2-SHA256 hashing with Django password complexity validators and JWT Bearer tokens (`SimpleJWT`) supporting refresh rotation & logout blacklisting.
2. **Role-Based Access Control (RBAC)**: Strict DRF permission classes (`IsAdminRole`, `IsCustomerRole`, `IsCustomerOwnerOrAdmin`) enforce isolation between Customer and Administrator portals.
3. **Upload & Document Access Security**: Claim attachments allow only `.pdf`, `.png`, `.jpg`, `.jpeg` up to `5 MB`, and downloads are served strictly through an authenticated ownership-checked endpoint (`/api/claims/documents/<id>/download/`).
4. **Cash-Free Payment Safety**: `/api/payments/simulate/` explicitly rejects requests containing card numbers, CVVs, or expiry fields.
5. **Auditability**: Sensitive mutations are recorded in `Audit_Logs`.
6. **CSV Formula Injection Neutralization**: Report CSV cells prefixed with `=`, `+`, `-`, `@`, tab, or CR are neutralized with a leading apostrophe (`'`).
7. **Automated Security Verification (`backend/tests/`)**: Verified across `test_jwt_claims.py`, `test_policy_idor_guards.py`, `test_payment_receipt_idor.py`, `test_claim_upload_validation.py`, `test_notifications_owner_guard.py`, and `test_analytics_csv_safety.py`.
