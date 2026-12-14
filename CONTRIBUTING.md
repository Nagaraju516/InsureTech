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
