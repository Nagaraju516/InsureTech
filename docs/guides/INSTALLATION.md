# InsureTech – Installation & Local Deployment Guide

InsureTech runs **100% locally** on Windows or Linux with **zero external API keys** and **zero paid dependencies**.

## Prerequisites
- **Python 3.11 – 3.13** (`pip`)
- **Node.js 18+ / 20+** (`npm`) for running/building the React SPA
- **MySQL 8.x** (optional; **SQLite** is preconfigured as zero-setup local development fallback)
- **Java JDK 17+** & **Apache Maven 3.9+** + Chrome (for Selenium/TestNG automation)

---

## 1. Backend Setup (`backend/`)

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

Create `.env` from `.env.example`:
```bash
cp .env.example .env
```
> By default `DB_ENGINE=sqlite` works out of the box. To switch to **MySQL**, create `insuretech_db`, load `database/schema/schema.sql` (or let Django migrate), install `PyMySQL` or `mysqlclient`, and set `DB_ENGINE=mysql` in `.env`.

Run migrations, seed synthetic data & train local AI models, and start the API server:
```bash
python manage.py migrate
python manage.py seed_data
python manage.py runserver 8000
```

Local demo accounts seeded by `seed_data`:
- **Customer:** `customer_demo` / `InsureUser#2026`
- **Admin:** `admin_demo` / `InsureAdmin#2026`

## 2. Frontend Setup (`frontend/`)

```bash
cd frontend
npm install
npm start
```
The React FinTech application runs at `http://localhost:3000` (or `http://127.0.0.1:3000`) and talks to `http://127.0.0.1:8000/api` (configurable via `VITE_API_BASE_URL`).

## 3. Running Automated Tests

### Backend Pytest Suite
```bash
cd backend
pytest
```

### Selenium + TestNG + Maven UI Automation
Ensure both backend (`:8000`) and frontend (`:3000`) are running, then:
```bash
cd testing/automation
mvn test -DbaseUrl=http://127.0.0.1:3000 -Dheadless=true
```
TestNG HTML/Surefire reports are generated in `testing/automation/target/surefire-reports/`.

## 4. Publishing to GitHub
1. Create a new repository on GitHub (e.g., `insuretech`).
2. Add remote and push branches (`main`, `develop`, and feature branches):
   ```bash
   git remote add origin https://github.com/<your-org>/insuretech.git
   git push -u origin main
   git push -u origin develop
   ```
3. Enable branch protection on `main` and `develop` per `CONTRIBUTING.md`.

## 5. Quick Health & Build Verification
- **Backend Health Check**: `GET http://127.0.0.1:8000/api/auth/health/?deep=true` should return `{"status": "ok", "database": "connected"}`.
- **Frontend Production Build**: Run `npm run build` inside `frontend/` to verify zero Vite/JSX bundle errors.
- **Database Integrity Checks**: Run `database/schema/verify_indexes.sql` (MySQL) and `database/seed_data/verify_seed.sql` (MySQL/SQLite).
