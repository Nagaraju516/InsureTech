# Test Execution Summary – InsureTech

## 1. Test Layers Implemented

| Layer | Framework / Tool | Location | Coverage Scope |
| :--- | :--- | :--- | :--- |
| Backend Unit & Integration | `pytest` + `pytest-django` | `backend/tests/` | Auth, RBAC, 4 Insurance Categories, Premium Calculator, Simulated Payments, Claims & Document Security, AI Risk/Fraud, Analytics, Ratings |
| Frontend Build Verification | `Vite` (`npm run build`) | `frontend/` | ES module bundling, JSX compilation, CSS assets |
| API Collection | Postman v2.1 | `testing/api/` | End-to-end Customer & Admin REST workflows |
| Manual QA | Markdown Checklist | `testing/manual/MANUAL_TEST_PLAN.md` | 12 positive, negative, and security manual test scenarios |
| Browser Automation | Java 17 + Maven + TestNG + Selenium | `testing/automation/` | POM UI flows, negative validations, RBAC route guards |

## 2. Verification Notes
- All backend automated tests run strictly locally against an isolated Django test database with zero external API keys.
- **Latest Full Backend Regression (`python -m pytest -q`)**: `89 passed in 489.16s (0:08:09)` (`System check identified no issues (0 silenced)`).
- **Latest Frontend Production Build (`npm run build`)**: `✓ 1681 modules transformed`, `✓ built in 10.24s`.
- **Postman Collections**: 10 modular v2.1 suites validated cleanly under `testing/api/collections/` alongside `InsureTech.postman_collection.json`.
- Selenium/TestNG POM files and `testing/automation/testng.xml` suites are structured cleanly; full Maven execution requires Apache Maven (`mvn`) + Chrome on the workstation with both `:8000` and `:3000` running.
