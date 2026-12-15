# InsureTech – Intelligent Insurance Management Platform

InsureTech is a centralized, locally runnable, full-stack insurance management web application built with **React.js**, **Django REST Framework**, **MySQL / SQLite**, **Scikit-learn**, and **Selenium + TestNG + Maven**.

> **Zero External API Key Policy**: All authentication, business logic, premium calculation, simulated payment processing, notifications, and AI/ML risk assessment & fraud detection run 100% locally with zero paid APIs or external API keys.

## Key Capabilities

- **Four Insurance Categories**: Health, Life, Vehicle, and Property insurance with category-specific eligibility, coverage, exclusions, premium calculators, and claims.
- **Role-Based Access Control**: Separate portals and permissions for **Customers** and **Administrators**.
- **Local AI/ML Intelligence (Advisory Only)**:
  - **Risk Assessment Engine**: Computes an illustrative 0–100 risk score with contributing factors and human-readable explanations.
  - **Fraud Detection Engine**: Combines Scikit-learn Isolation Forest / Random Forest scoring (trained on synthetic claim data) with transparent rule-based heuristics to flag suspicious claims for human admin review.
- **Simulated Cash-Free Payment Gateway**: Safe local transaction simulation with success/failure modes, transaction references, and receipts (never collects real card data).
- **Customer Feedback & Ratings**: Genuine 1–10 rating and review module with distribution stats, duplicate protection, and admin moderation.
- **Full Auditability**: In-app notifications, immutable admin audit logs, PDF certificates & receipts, and [SECURITY.md](SECURITY.md).

## Project Structure

```text
insuretech/
├── frontend/          # React.js SPA (Navy/White/Teal FinTech UI)
├── backend/           # Django + DRF REST API + ORM
├── ai_engine/         # Synthetic datasets, training scripts, risk & fraud models
├── database/          # SQL schemas, ER documentation, seed scripts
├── testing/           # Manual test plans, API collections, Selenium/TestNG suite
├── docs/              # SRS, architecture, diagrams, API, guides, reports
├── .github/           # Issue/PR templates, CI workflows, collaboration guide
├── README.md
├── CONTRIBUTING.md
└── LICENSE
```

## Quick Start (Local Development)

See [Installation Guide](docs/guides/INSTALLATION.md) for detailed Windows/Linux setup instructions.

1. **Backend**:
   ```bash
   cd backend
   python -m venv .venv
   # Activate .venv, then:
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py seed_data
   python manage.py runserver
   ```
2. **Frontend**:
   ```bash
   cd frontend
   npm install
   npm start
   ```

## Disclaimer

Premium formulas, tax rates, risk scores, and payment transactions are **illustrative demonstration implementations** for educational/intermediate engineering purposes and do not represent real insurer underwriting or live financial transactions.

## Verification & Quality Status
- **Backend Automated Tests (`pytest`)**: `89 passed` cleanly against local SQLite test DB (`python manage.py check`: `0` issues).
- **Frontend Production Build (`vite build`)**: Built cleanly (`1681` modules transformed).
- **API & UI Suites**: 10 modular Postman collections under `testing/api/collections/` and Selenium WebDriver + TestNG POM suite under `testing/automation/`.
