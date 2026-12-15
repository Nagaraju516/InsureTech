# Recommended GitHub Branch Protection Settings

To enforce disciplined team collaboration on `InsureTech`, configure the following GitHub repository rules under **Settings -> Branches -> Add branch protection rule**.

## Protected Branch: `main`
- **Require a pull request before merging**: Enabled
  - **Require approvals**: `1` reviewer minimum
  - **Dismiss stale pull request approvals when new commits are pushed**: Enabled
- **Require status checks to pass before merging**: Enabled
  - Required checks from `.github/workflows/ci.yml`:
    - `backend-tests`
    - `frontend-build`
    - `ai-engine-check`
- **Require conversation resolution before merging**: Enabled
- **Do not allow bypassing the above settings / Restrict force pushes**: Enabled

## Integration Branch: `develop`
- **Require a pull request before merging**: Enabled (all `feature/*`, `fix/*`, `test/*`, `docs/*` branches merge here first)
- **Require status checks to pass before merging**: Enabled (`backend-tests`, `frontend-build`, `ai-engine-check`)
- **Automatically delete head branches**: Enabled cleanly after PR merge

## Naming Conventions
- Features: `feature/<scope>`
- Bug fixes: `fix/<scope>`
- Tests & Automation: `test/<scope>`
- Documentation: `docs/<scope>`
- Maintenance/CI: `chore/<scope>`
