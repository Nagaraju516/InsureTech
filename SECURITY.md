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
