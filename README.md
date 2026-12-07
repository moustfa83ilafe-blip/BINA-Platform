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
8. Open the frontend at http://localhost:5173 and check readiness at http://localhost:5173/api/v1/health/ready. The API and PostgreSQL ports are not published to the internet; the browser reaches the API through the Nginx reverse proxy. Set `WEB_PORT=80` when publishing the frontend on a standard HTTP port, and terminate HTTPS at a trusted reverse proxy/load balancer.

Sign in with the organization code, administrator email and password. Public registration remains disabled by default.

## Implemented application areas
- Authentication and current-user profile
- Organization-scoped buildings, spaces and assets
- Maintenance requests and work orders
- Inventory and work-order material records
- Contract listing, creation, update and deletion
- User listing, creation, role assignment and account activation/deactivation
- Automatic tenant-scoped audit entries for authorized record changes, with an administrator/manager audit log viewer
- Arabic dashboard navigation, live operational KPI cards and data tables
- Private notifications inbox with unread count and recipient-only read actions
- Private attachments for buildings, assets, maintenance requests and work orders (PDF/PNG/JPG/WEBP, maximum 10 MB), with authenticated download and a persistent private Docker volume
- Tenant-scoped CSV export for buildings, spaces, assets, maintenance, work orders, inventory, materials, contracts and authorized administration logs/users, with spreadsheet formula-injection protection
- Private notification inbox with unread count, recipient-only listing, mark-as-read and mark-all-as-read actions

The frontend provides create/list/edit workflows for the main operational records, user activation, contract status controls and permission-aware deletion. The API also provides validated tenant-scoped update and delete operations. Advanced analytical reports, external integrations and deeper business-specific workflows remain planned work. Notification and attachment APIs are integrated with the Arabic frontend and covered by backend integration tests.

## CI and tests
GitHub Actions runs Alembic migrations and backend tests against PostgreSQL 16, then builds and tests the React frontend. For local backend tests, use a disposable PostgreSQL database and set `DATABASE_URL` and `JWT_SECRET_KEY` before running:
```bash
cd backend
pip install -r requirements.txt
PYTHONPATH=. DATABASE_URL=postgresql+psycopg://bina:bina@localhost:5432/bina JWT_SECRET_KEY=local-test-secret-at-least-32-characters pytest -q tests
```

## Security and deployment notes
- Never use example secrets in production; production startup rejects placeholder/short JWT secrets, public registration, and wildcard CORS origins.
- Restrict `CORS_ORIGINS` to trusted frontend origins.
- Keep public registration disabled. The bootstrap utility is only for an empty database.
- The API is reachable through the Nginx reverse proxy; API and PostgreSQL host ports remain unpublished by default. Business API requests require an active JWT identity. ORM reads and writes are scoped to the authenticated organization.
- Baseline write policies: admins/managers manage tenant records; engineers manage facilities, assets, maintenance, work orders and inventory; technicians manage maintenance requests, work orders and materials; staff/viewers are read-only.
- The role matrix and tenant isolation need further integration/security review before production deployment.
- Uploaded files are stored in the dedicated `bina_private_uploads` Docker volume, outside the public web root. Back up this volume together with PostgreSQL and test restoring both; metadata without its file volume is incomplete.
- Back up PostgreSQL regularly and test restoration before live use.
