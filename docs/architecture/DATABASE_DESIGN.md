# Database Design – InsureTech

## 1. Overview
InsureTech uses a normalized relational schema (3NF) with 15 core tables (14 required domain tables plus `Platform_Ratings` for the genuine 1–10 feedback system). The Django ORM models support **MySQL 8.x** in production and **SQLite** as a zero-setup local development fallback.

## 2. Table Catalog
1. **`Users`**: Authentication identity, hashed passwords, `role` (`CUSTOMER` | `ADMIN`), timestamps.
2. **`Customers`**: 1:1 customer profile (phone, DOB, address, city, state, postal code, occupation, emergency contact).
3. **`Insurance_Categories`**: `HEALTH`, `LIFE`, `VEHICLE`, `PROPERTY` with eligibility & claim requirement summaries.
4. **`Insurance_Products`**: Category products with structured JSON coverage details, exclusions, eligibility rules, min/max coverage, base rate %, duration bounds, active toggle.
5. **`Policy_Holders`**: Insured person/asset metadata (relationship, DOB, nominee details, vehicle registration/type, property address/value, declared risk factors).
6. **`Policies`**: Issued policies (`policy_number`, `coverage_amount`, `premium_amount`, `duration_years`, `coverage_tier`, `start_date`, `end_date`, `status`).
7. **`Premium_Calculations`**: Persisted illustrative calculation snapshots (inputs, base premium, loading, discount, sample tax, final premium, JSON breakdown).
8. **`Payments`**: Simulated cash-free transactions (`transaction_reference`, `amount`, `status`, `failure_reason`, `receipt_number`, `paid_at`).
9. **`Claims`**: Customer claims (`claim_reference`, `claim_amount`, `approved_amount`, `incident_date`, `status`, `admin_remarks`, `reviewed_by`, `reviewed_at`).
10. **`Claim_Documents`**: Validated uploaded evidence files linked to claims.
11. **`Risk_Assessments`**: Local AI/ML advisory underwriting risk scores (0–100), category, contributing factors, explanation, `is_advisory=True`.
12. **`Fraud_Alerts`**: Local AI/ML + rule-based advisory suspicious-claim alerts (`fraud_score`, `severity`, `suspicious_indicators`, `explanation`, `review_recommendation`, `status`).
13. **`Notifications`**: In-app user/admin notifications with read tracking.
14. **`Audit_Logs`**: Immutable operational trail for security and compliance.
15. **`Platform_Ratings`**: Genuine 1–10 customer feedback with `(user_id, reviewable_type, reviewable_id)` unique constraint and admin moderation flags.

## 3. Referential Integrity & Indexing
- Foreign keys enforce parent-child consistency (`ON DELETE CASCADE` for user-owned records, `ON DELETE RESTRICT` for catalog/product references).
- Indexes on `Users.role`, `Insurance_Products.category_id`, `Policies.customer_id`, `Policies.status`, `Payments.policy_id`, `Claims.status`, `Fraud_Alerts.status`, `Notifications.(user_id, is_read)`, and `Audit_Logs.action`.

## 4. Schema & Seed Verification Scripts
- [`database/schema/verify_indexes.sql`](../../database/schema/verify_indexes.sql): Verifies table counts, secondary indexes, and foreign-key constraints on MySQL 8+.
- [`database/seed_data/verify_seed.sql`](../../database/seed_data/verify_seed.sql): Confirms all 4 insurance categories, 8 active products, role distribution (`ADMIN`/`CUSTOMER`), and `0` fabricated `platform_ratings` rows after `seed_data`.
