# BINA Platform

Integrated Facility Management Platform for organizations, buildings, spaces, assets, maintenance, work orders, inventory and contracts.

## Stack
- API: Python 3.12, FastAPI, SQLAlchemy 2, Alembic
- Database: PostgreSQL 16, schema `bina`
- Authentication: JWT access tokens and Argon2 password hashing
- Frontend: React 18, TypeScript and Vite (Arabic RTL starter)
- Local orchestration: Docker Compose

## Quick start
1. Copy `.env.example` to `.env`; set a unique `JWT_SECRET_KEY` and database password.
2. Keep `ALLOW_PUBLIC_REGISTRATION=true` only while creating the first tenant administrator; set it to `false` afterwards.
3. Run `docker compose up --build` from the repository root.
4. API docs: http://localhost:8000/docs; frontend: http://localhost:5173.

Register the initial tenant with `POST /api/v1/auth/register`. Sign in with organization code, email and password at `POST /api/v1/auth/login`; use the returned bearer token with `GET /api/v1/auth/me`.

## Backend tests
`cd backend && pip install -r requirements.txt && PYTHONPATH=. DATABASE_URL=sqlite:///./test.db JWT_SECRET_KEY=local-test-secret pytest -q`

## Security and deployment
- Never use example secrets in production; production startup rejects the placeholder JWT secret.
- Restrict `CORS_ORIGINS` to trusted frontend origins.
- Business routes require an active JWT identity. ORM reads and writes are scoped to the authenticated organization; organization provisioning is limited to the onboarding route.
- Baseline write policies: admins/managers manage all tenant records; engineers manage facilities, assets, maintenance, work orders, inventory and contracts; technicians manage maintenance requests, work orders and materials; staff/viewers are read-only.
- Review and apply Alembic migrations before deployment. Validate policies against the final business workflow before production launch.
