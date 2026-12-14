# Local Deployment & Pre-Demonstration Checklist

1. **Environment Configuration**
   - Copy `backend/.env.example` to `backend/.env` and set a unique `DJANGO_SECRET_KEY`.
   - Confirm `DB_ENGINE=sqlite` (zero-config) or configure MySQL 8 per `database/schema/MYSQL_SETUP.md`.
2. **Database & Local AI/ML Preparation**
   - Run `python manage.py migrate`.
   - Run `python manage.py seed_data` (trains local underwriting & fraud models and populates 4 categories + 8 products).
3. **Verification Before Demo**
   - Backend tests: `cd backend && pytest`
   - Frontend build: `cd frontend && npm run build`
4. **Launch Local Services**
   - Backend API: `cd backend && python manage.py runserver 127.0.0.1:8000`
   - Frontend UI: `cd frontend && npm start`
   - Open `http://localhost:3000` (Frontend) and `http://127.0.0.1:8000/api/docs/` (Swagger UI).
