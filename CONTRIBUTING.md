# Contributing to InsureTech

Thank you for contributing to **InsureTech – Intelligent Insurance Management Platform**.

## Branching Model

- `main`: Protected production-ready baseline.
- `develop`: Integration branch for completed feature branches.
- Feature branches:
  - `feature/authentication`
  - `feature/customer-dashboard`
  - `feature/policy-management`
  - `feature/premium-calculator`
  - `feature/payment-management`
  - `feature/claim-management`
  - `feature/ai-risk-assessment`
  - `feature/fraud-detection`
  - `feature/admin-dashboard`
  - `feature/testing`
  - `feature/documentation`

## Branch Protection Recommendations (GitHub)
1. Protect `main` and `develop`: require pull requests before merging.
2. Require at least 1 approving review from a teammate.
3. Require status checks (backend pytest + frontend build + lint) to pass before merge.
4. Disallow force-pushes and direct commits to `main`.

## Commit Convention (Conventional Commits)
- `feat:` New feature (`feat: add customer registration`)
- `fix:` Bug fix (`fix: resolve premium calculation rounding`)
- `test:` Tests (`test: add claim submission test cases`)
- `docs:` Documentation (`docs: update installation guide`)
- `refactor:` Refactoring (`refactor: simplify claim status transition guard`)
- `style:` Formatting/UI polish (`style: refine navy dashboard card spacing`)
- `chore:` Tooling/dependencies (`chore: pin Django and DRF versions`)

## Pull Request & Code Review Guidelines
- Keep PRs small, focused on one issue/task, and linked to an issue where applicable.
- Include manual or automated test evidence in the PR description.
- Never commit `.env` files, secrets, passwords, or PII.
- Confirm zero external paid API keys or third-party billing dependencies.

## Step-by-Step Local Verification Before Opening a PR
1. Branch cleanly from `develop`:
   `git checkout develop && git checkout -b feature/<short-topic>`
2. Run backend checks and tests:
   `cd backend && python manage.py check && pytest`
3. Verify frontend production bundle builds cleanly:
   `cd frontend && npm run build`
4. Reference [CODE_REVIEW_GUIDELINES.md](docs/guides/CODE_REVIEW_GUIDELINES.md) and [BRANCH_PROTECTION.md](docs/guides/BRANCH_PROTECTION.md).
