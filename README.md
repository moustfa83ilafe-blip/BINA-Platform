# BINA Platform

Integrated Facility Management Platform for organizations, buildings, spaces, assets, maintenance, work orders, inventory, work-order materials and contracts.

## Current stack
- API: Python 3.12, FastAPI, SQLAlchemy 2, Alembic
- Database: PostgreSQL 16, schema `bina`
- Authentication: JWT access tokens and Argon2 password hashing
- Frontend: React 18, TypeScript and Vite with Arabic RTL interface; production container served by Nginx
- Local orchestration: Docker Compose

## First-time setup
1. Copy `.env.example` to `.env`.
2. Set a unique long `JWT_SECRET_KEY` and a strong `POSTGRES_PASSWORD`; put the same password in the `DATABASE_URL` connection string.
3. Fill in the `BOOTSTRAP_*` variables with the first organization and administrator details. Use an administrator password of at least 14 characters.
4. Keep `ALLOW_PUBLIC_REGISTRATION=false`; the first administrator is created by the one-time bootstrap utility, not by opening public registration.
5. Start PostgreSQL: `docker compose up -d db`.
6. Apply migrations and create the first tenant administrator:
   `docker compose run --rm api sh -c "alembic upgrade head && python scripts/bootstrap_admin.py"`
   The script refuses to run if an organization already exists.
7. Start the application: `docker compose up --build -d`.
8. Open the frontend at http://localhost:5173, API documentation at http://localhost:8000/docs, and readiness at http://localhost:8000/api/v1/health/ready.

Sign in with the organization code, administrator email and password. Public registration remains disabled by default.

## Implemented application areas
- Authentication and current-user profile
- Organization-scoped buildings, spaces and assets
- Maintenance requests and work orders
- Inventory and work-order material records
- Contract listing, creation, update and deletion
- User listing, creation, role assignment and account activation/deactivation
- Automatic tenant-scoped audit entries for authorized record changes, with an administrator/manager audit log viewer
- Arabic dashboard navigation and data tables

The frontend provides create/list workflows for the main operational records and permission-aware delete actions. The API also provides validated full-record replacement (PUT) and deletion (DELETE) for tenant-scoped operational resources. Inline edit forms for every module, reporting, notifications, integrations, and deeper business-specific workflows remain planned work and must be completed before describing the product as fully production-ready.

## CI and tests
GitHub Actions runs Alembic migrations and backend tests against PostgreSQL 16, then builds and tests the React frontend. For local backend tests, use a disposable PostgreSQL database and set `DATABASE_URL` and `JWT_SECRET_KEY` before running:
```bash
cd backend
pip install -r requirements.txt
PYTHONPATH=. DATABASE_URL=postgresql+psycopg://bina:bina@localhost:5432/bina JWT_SECRET_KEY=local-test-secret-at-least-32-characters pytest -q tests
```

## Security and deployment notes
- Never use example secrets in production; production startup rejects the placeholder JWT secret.
- Restrict `CORS_ORIGINS` to trusted frontend origins.
- Keep public registration disabled. The bootstrap utility is only for an empty database.
- Business API requests require an active JWT identity. ORM reads and writes are scoped to the authenticated organization.
- Baseline write policies: admins/managers manage tenant records; engineers manage facilities, assets, maintenance, work orders and inventory; technicians manage maintenance requests, work orders and materials; staff/viewers are read-only.
- The role matrix and tenant isolation need further integration/security review before production deployment.
- Back up PostgreSQL regularly and test restoration before live use.
