# Seed Data & Genuine Ratings Policy

Running `python manage.py seed_data` initializes:
- **4 Insurance Categories**: `HEALTH`, `LIFE`, `VEHICLE`, `PROPERTY`.
- **8 Insurance Products**: 2 plans per category with structured coverage details, exclusions, and eligibility rules.
- **2 Synthetic Local Dev Users**:
  - `admin_demo` (`ADMIN`, default password `InsureAdmin#2026`, override via `SEED_ADMIN_PASSWORD`)
  - `customer_demo` (`CUSTOMER`, default password `InsureUser#2026`, override via `SEED_CUSTOMER_PASSWORD`)
- **Sample Policies, Simulated Payments, Claims, Risk Assessments, Fraud Alerts, and Notifications**.

> **Zero Fabricated Ratings Policy**: `seed_data` intentionally creates **0** `Platform_Ratings` rows. All 1–10 ratings and reviews displayed in the UI come strictly from genuine authenticated submissions.
