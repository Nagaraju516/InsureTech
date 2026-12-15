# Software Architecture & UI/UX Design
## InsureTech – Intelligent Insurance Management Platform

## 1. High-Level Architecture
InsureTech follows a clean **3-tier modular architecture** running 100% locally:

1. **Presentation Layer (`frontend/`)**:
   - **React.js** Single Page Application (SPA) with **React Router v6** and **Axios**.
   - Responsive FinTech design system: Deep Navy (`#0B1F3A`), Crisp White (`#FFFFFF`), Slate (`#F8FAFC`), and Teal (`#0D9488`) accents.
   - Role-guarded routes (`Public`, `Customer`, `Admin`).
2. **Application & API Layer (`backend/`)**:
   - **Django + Django REST Framework (DRF)** with modular domain apps:
     - `accounts`: Custom User model (`CUSTOMER` / `ADMIN`), JWT auth (`SimpleJWT`), local password reset demo, audit hooks.
     - `customers`: Customer profiles, addresses, DOB, dashboard summary.
     - `insurance`: `InsuranceCategory` (Health, Life, Vehicle, Property) & `InsuranceProduct` catalog, comparison, eligibility.
     - `policies`: `PolicyHolder` & `Policy` lifecycle (purchase, nominee/vehicle/property metadata, renewal, status).
     - `premiums`: Category-specific illustrative premium calculators & persisted `PremiumCalculation` history.
     - `payments`: Cash-free simulated payment gateway, transaction references, receipts.
     - `claims`: Claim submission, validated local file uploads (`ClaimDocument`), status transitions, admin review.
     - `intelligence`: Local AI/ML bridge calling `ai_engine/` for `RiskAssessment` & `FraudAlert` (strictly advisory).
     - `notifications`: In-app notification center + renewal/admin alert triggers.
     - `analytics`: Admin dashboard metrics, charts data, reports, `AuditLog` viewer, and 1–10 `PlatformRating` feedback module.
3. **Local AI/ML Layer (`ai_engine/`)**:
   - Synthetic dataset generator for underwriting risk and claim fraud patterns.
   - Local Scikit-learn models (or deterministic NumPy/Scikit-learn fallback if needed) + rule-based transparent explainability.
4. **Persistence Layer (`database/` & Django ORM)**:
   - Normalized 14+ table relational schema supporting **MySQL** (primary production target) and **SQLite** (zero-config local dev fallback).

## 2. Security Architecture
- PBKDF2-SHA256 password hashing (Django default).
- JWT Bearer authentication + role-based DRF permission classes (`IsCustomerOwner`, `IsAdminRole`).
- ORM parameterized queries preventing SQL injection.
- File upload extension + MIME/size validation (`pdf`, `png`, `jpg`, `jpeg`, <= 5 MB) with authenticated download endpoint (no unguarded public media listing).
- `AuditLog` records every sensitive action (logins, product changes, policy purchases, claim decisions, fraud alert resolutions, rating moderation).

## 3. JWT Lifecycle & RBAC Permission Matrix
- **Token Claims & Rotation**: Access tokens live `2 hours` and include `role` and `username`; refresh tokens rotate on use (`ROTATE_REFRESH_TOKENS=True`) and are blacklisted on `/api/auth/logout/`.
- **Object Ownership Guards**:
  - `CUSTOMER`: Restricted strictly to own `Customer`, `Policy`, `Payment`, `Claim`, `ClaimDocument`, `Notification`, and `RiskAssessment` rows.
  - `ADMIN`: Unlocks `IsAdminRole` analytics, customer management, product management, claim review/approval/settlement, fraud alert triage, CSV reports, and audit logs.
  - Public routes: `/insurance/categories/`, `/insurance/products/`, `/premiums/calculate/`, `/premiums/config/`, `/analytics/ratings/` (`GET`), and `/auth/health/`.
