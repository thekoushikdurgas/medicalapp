# Changelog

All notable changes to Pharmacy Fantasy are recorded here.

The project is in an initial scaffold/documentation phase. This file will follow a Keep a Changelog-style structure.

## [Unreleased]

### Added

- Staging backend deploy workflow now ends with a **Show staging URLs** step that prints the frontend, API, GraphQL, bill-upload, Postgres, and Redis table without database passwords.
- Staging backend deploy now fails when `STAGING_EC2_*` secrets are missing, supports `workflow_dispatch`, and smoke-tests public health, GraphQL, and Amplify login after SSH deploy.
- Staging deploys recreate Nginx after the backend container so the proxy does not keep a stale Docker IP and return 502.
- Local and online env files for `backend/` and `frontend/`, with committed `.example` templates. Host API loads `backend/.env.local` by default and `backend/.env.online` when `PF_ENV=online`. Amplify copies `frontend/.env.online` to `.env.production` before `next build`.
- Online env files now point at the live staging GraphQL host `https://13-202-125-195.sslip.io/graphql` and Amplify origin `https://staging.d35tldblw1992n.amplifyapp.com`. Secrets stay out of git.
- AWS staging deploy artifacts: `docker-compose.staging.yml`, `infra/nginx/pharmacy-fantasy.staging.conf`, root `amplify.yml`, `.env.staging.example`, `scripts/deploy/ec2_backend_deploy.sh`, `.github/workflows/deploy-staging-backend.yml`, and operator runbook `docs/runbooks/STAGING_AWS.md`.
- Staging deploy contract tests in `backend/tests/test_staging_deploy_contract.py`.
- Windows `start.bat` launcher for hybrid, local, and Docker Compose startup, migrations, and local seed. Local CMD mode rewrites Postgres/Redis to host ports `15432`/`6379` and frontend GraphQL to `:8000`.
- Alembic `0003_bill_documents` now creates PostgreSQL enums once, matching the `0002` `create_type=False` pattern.
- Hybrid dashboard shell: role-sectioned left nav, center workbench, and optional staff Quick Actions rail.
- Initial monorepo foundation for backend, web frontend and chemist Android client.
- Project architecture, domain, security, API, database, testing and operations documentation.
- Expanded directory and documentation scaffold.

### Changed

- Documented AWS staging (EC2 + Amplify) separately from production deployment. Online env files now use the live staging API and Amplify URLs.
- Staging backend CD now waits for both backend and frontend CI checks before SSH deploy.
- Staging deploy no longer re-runs the same backend and frontend CI jobs that `.github/workflows/ci.yml` already ran for that commit.
- CI lint, report tests, GitHub Action runtimes, and Next.js 14.2 patch level were updated so push workflows can pass.
- Clarified that chemist approval is required before order placement.
- Clarified that supplier offers do not constitute sellable inventory.

### Known limitations

- Several domain folders and route files are placeholders.
- Supplier portal and complete supplier onboarding are not yet implemented.
- Full end-to-end order-to-cash workflow requires implementation and verification.
