# InsureTech Code Review Guidelines

Every Pull Request targeting `develop` or `main` must pass this structured engineering review checklist before merge.

## 1. Zero-External-API & Local-First Compliance
- Confirm zero API keys, paid third-party SDKs, external AI endpoints, or payment gateway secrets are introduced.
- Verify AI/ML additions run locally via `ai_engine/` (Scikit-learn / NumPy / deterministic rules) and remain **advisory only** (never auto-approving or auto-rejecting claims).

## 2. Security, RBAC & Object Ownership (IDOR)
- Customer endpoints must scope querysets strictly to `request.user`.
- Admin endpoints must explicitly declare `IsAdminRole` (`permission_classes = [IsAdminRole]`).
- Claim document uploads must validate extension, MIME type, and file size (`<= 5 MB`), and downloads must enforce owner-or-admin access.
- CSV exports must sanitize spreadsheet formula prefixes (`=`, `+`, `-`, `@`).

## 3. Database & Django ORM Integrity
- Avoid raw string-interpolated SQL; use Django ORM parameterized queries.
- Run `python manage.py makemigrations --check --dry-run` whenever models change.
- Verify created/updated timestamps and foreign-key relationships remain intact.

## 4. Frontend Accessibility & FinTech UI Consistency
- Preserve the Navy (`#0B1F3A`), White (`#FFFFFF`), and Teal (`#0D9488`) visual system.
- Include explicit loading, empty, and error states for every API-backed view.
- Verify `npm run build` succeeds without warnings or broken imports.

## 5. Testing Evidence Requirement
- Backend PRs must include passing `pytest` test cases covering positive, negative, and authorization boundary cases.
- UI PRs must include `npm run build` output and manual or Selenium verification notes.
