# BINA Platform

Integrated Facility Management Platform for organizations, buildings, spaces, assets, maintenance, work orders, inventory and contracts.

## Stack
- API: Python 3.12, FastAPI, SQLAlchemy 2, Alembic
- Database: PostgreSQL 16, schema `bina`
- Authentication: JWT access tokens and Argon2 password hashing
- Frontend: React 18, TypeScript and Vite (Arabic RTL starter)
- Local orchestration: Docker Compose

## Quick start
1. Copy `.env.example` to `.env` and set a unique `JWT_SECRET_KEY` and database password.
2. Run `docker compose up --build` from the repository root.
3. API docs: http://localhost:8000/docs
4. Frontend: http://localhost:5173

The first organization administrator can be bootstrapped with `POST /api/v1/auth/register`; sign in with `POST /api/v1/auth/login`, then use the bearer token with `GET /api/v1/auth/me`.

## Backend tests
`cd backend && pip install -r requirements.txt && PYTHONPATH=. DATABASE_URL=sqlite:///./test.db JWT_SECRET_KEY=local-test-secret pytest -q`

## Important deployment notes
- Never use the example JWT or database secrets in production.
- Restrict `CORS_ORIGINS` to trusted frontend origins.
- Apply reviewed Alembic migrations before deploying schema changes.
- The API now requires authentication for business routes and applies organization scoping to ORM reads and writes. Individual role policies still need to be assigned to each business action before production deployment.
- Public administrator registration is intended only for initial tenant bootstrap; disable or protect it after provisioning in a production environment.
