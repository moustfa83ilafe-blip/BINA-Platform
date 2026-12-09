# BINA Platform

Integrated Facility Management Platform for organizations, buildings, spaces, assets, maintenance, work orders, inventory, work-order materials and contracts.


## Committee presentation pack (Arabic, English and French)
- [Arabic executive brief](docs/committee-brief-ar.md) · [English](docs/committee-brief-en.md) · [Français](docs/committee-brief-fr.md)
- [Arabic demo guide and committee Q&A](docs/committee-demo-ar.md) · [English](docs/committee-demo-en.md) · [Français](docs/committee-demo-fr.md)
- Readiness checklist: [العربية](docs/committee-readiness-checklist-ar.md) · [English](docs/committee-readiness-checklist-en.md) · [Français](docs/committee-readiness-checklist-fr.md)

These documents distinguish implemented features from planned integrations and production deployment prerequisites. Use fictional test data during demonstrations.
- Trilingual video storyboard and narration: [العربية](docs/demo-video-script-ar.md) · [English](docs/demo-video-script-en.md) · [Français](docs/demo-video-script-fr.md)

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

## Provisioning additional organizations

Additional tenants are created only by a trusted server operator; there is no public tenant-signup endpoint or self-service billing in this release. After the initial administrator bootstrap, set the following variables in the trusted VPS shell (do not commit them or paste passwords into chat):

```bash
export PROVISION_ORG_CODE="NEW-ORG-CODE"
export PROVISION_ORG_NAME_AR="اسم المؤسسة"
export PROVISION_ORG_TYPE="facility_owner"
export PROVISION_ADMIN_NAME_AR="اسم مدير المؤسسة"
export PROVISION_ADMIN_EMAIL="admin@example.com"
read -rsp "Initial administrator password: " PROVISION_ADMIN_PASSWORD
printf '\n'
export PROVISION_ADMIN_PASSWORD
export PROVISION_ADMIN_LANGUAGE="ar"
docker compose run --rm \
  -e PROVISION_ORG_CODE -e PROVISION_ORG_NAME_AR -e PROVISION_ORG_TYPE \
  -e PROVISION_ADMIN_NAME_AR -e PROVISION_ADMIN_EMAIL -e PROVISION_ADMIN_PASSWORD \
  -e PROVISION_ADMIN_LANGUAGE \
  -e PROVISION_ORG_NAME_EN -e PROVISION_ORG_NAME_FR \
  -e PROVISION_ADMIN_NAME_EN -e PROVISION_ADMIN_NAME_FR \
  api python scripts/provision_organization.py
unset PROVISION_ADMIN_PASSWORD PROVISION_ADMIN_EMAIL
```

Optional variables: `PROVISION_ORG_NAME_EN`, `PROVISION_ORG_NAME_FR`, `PROVISION_ADMIN_NAME_EN`, and `PROVISION_ADMIN_NAME_FR`. The command rejects duplicate organization codes and weak initial passwords. Store the initial password securely and require the administrator to change it through an approved account-management process.

## Implemented application areas
- Authentication and current-user profile
- Organization-scoped buildings, spaces and assets
- Maintenance requests and work orders
- Inventory and work-order material records with transactional stock deduction, insufficient-stock prevention, and automatic cost reconciliation when material usage is edited or removed
- Contract listing, creation, update and deletion
- User listing, creation, role assignment and account activation/deactivation
- Automatic tenant-scoped audit entries for authorized record changes, with an administrator/manager audit log viewer
- Arabic dashboard navigation, live operational KPI cards and data tables
- Private notifications inbox with unread count and recipient-only read actions
- Private attachments for buildings, assets, maintenance requests and work orders (PDF/PNG/JPG/WEBP, maximum 10 MB), stored in PostgreSQL as BYTEA and served through authenticated downloads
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
- Baseline write policies: admins/managers manage tenant records; engineers manage facilities, assets, maintenance, work orders and inventory; technicians cannot create work orders and can update execution progress, record materials, and upload/delete their own attachments only for work orders assigned to them. Staff/viewers are read-only except for future approved request-submission workflows.
- The role matrix and tenant isolation need further integration/security review before production deployment.
- Uploaded attachment content is stored in PostgreSQL (`BYTEA`) and is included in database backups. Test database restoration before live use; the temporary free demo database has no managed backups.
- Back up PostgreSQL regularly and test restoration before live use. The coordinated backup script briefly pauses public web traffic so the database dump and private-file archive represent the same operational snapshot.
- Interactive API documentation is disabled when `ENVIRONMENT=production`; security headers and HSTS are applied at the web edge.


## Production deployment (VPS + automatic HTTPS)

The repository includes a production reverse-proxy overlay using Caddy. Caddy obtains and renews TLS certificates automatically. The frontend is bound to the host loopback address by default; the API and PostgreSQL are not published on host ports.

### Before deployment
- A Linux VPS (recommended starting point: 2 vCPU, 4 GB RAM, 40 GB SSD; increase capacity for large file volumes or many users).
- A domain name with its DNS A record pointing to the VPS public IPv4 address. Configure an AAAA record only if IPv6 is correctly routed to the same host.
- Firewall access for SSH (22), HTTP (80) and HTTPS (443); do not open PostgreSQL (5432) or the API (8000).
- Docker Engine and the Docker Compose plugin installed from the official Docker documentation.
- A reviewed, non-draft release commit. Do not deploy the current draft branch as a live production release.

### Configure the server
1. Clone the approved release to the VPS and enter the repository directory.
2. Create the environment file: `cp .env.example .env`.
3. Edit `.env` and set:
   - `ENVIRONMENT=production`
   - `JWT_SECRET_KEY` to a unique random value of at least 32 characters (for example, generate one with `openssl rand -hex 48`).
   - `POSTGRES_PASSWORD` to a unique strong password, and set the identical password in `DATABASE_URL`. A hexadecimal value from `openssl rand -hex 32` avoids URL-encoding issues.
   - `CORS_ORIGINS=https://your-real-domain.example`
   - `DOMAIN=your-real-domain.example` and `CADDY_EMAIL=your-real-email@example.com`
   - `BOOTSTRAP_ORG_CODE`, `BOOTSTRAP_ORG_NAME_AR`, `BOOTSTRAP_ORG_TYPE`, `BOOTSTRAP_ADMIN_NAME_AR`, `BOOTSTRAP_ADMIN_EMAIL`, and a unique `BOOTSTRAP_ADMIN_PASSWORD` of at least 14 characters.
4. Keep `ALLOW_PUBLIC_REGISTRATION=false`. Protect `.env` (for example, `chmod 600 .env`) and never commit it.
5. Start PostgreSQL and run the one-time database migration plus first administrator bootstrap:
   ```bash
   docker compose up -d db
   docker compose run --rm api sh -c "alembic upgrade head && python scripts/bootstrap_admin.py"
   ```
   The bootstrap script refuses to create a second initial organization.
   After successful bootstrap, remove the `BOOTSTRAP_ADMIN_PASSWORD` value (and other one-time bootstrap values) from the server `.env` file.
6. Start the full HTTPS stack:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.production.yml up --build -d
   ```
7. Verify `https://your-real-domain.example/api/v1/health/ready` returns `{"status":"ready"}`, then open `https://your-real-domain.example` and sign in. Confirm the browser shows a valid HTTPS certificate.

### Updating a deployed release
Deploy only a reviewed, tagged release. Back up the database and uploads first, then check out the approved tag and run:
```bash
docker compose -f docker-compose.yml -f docker-compose.production.yml up --build -d
docker compose ps
```
Review the API logs and verify the readiness endpoint after every update. Keep the previous release commit available for rollback; database migrations may require a forward-fix rather than a code-only rollback.

### Backups and restore
The scripts in `ops/` back up PostgreSQL and private uploads together. Run them from the repository directory after loading the same environment values used by Compose:
```bash
set -a
. ./.env
set +a
./ops/backup.sh
```
Copy backups to encrypted off-server storage and periodically test a restore on a separate staging server. A restore is destructive and requires explicit confirmation:
```bash
set -a
. ./.env
set +a
CONFIRM_RESTORE=YES ./ops/restore.sh backups/bina-db-TIMESTAMP.dump backups/bina-uploads-TIMESTAMP.tar.gz
```
Keep the database dump and uploads archive from the same backup timestamp together.

### Production acceptance checklist
- [ ] DNS resolves to the VPS and HTTPS certificate is valid.
- [ ] Only SSH, HTTP and HTTPS are reachable externally; database and API ports remain private.
- [ ] First administrator can sign in; a second organization cannot read or modify the first organization's records.
- [ ] Test each role (admin, manager, engineer, technician, staff and viewer) against the approved permission matrix.
- [ ] Verify create, update, assignment, status transitions, inventory material usage, CSV export and private file upload/download.
- [ ] Verify backup and restore on a separate staging environment.
- [ ] Configure host monitoring, disk-space alerts, log retention, off-server encrypted backups and an incident contact.
- [ ] Complete an independent security review and user acceptance test before real operational data is entered.

**Deployment status:** production configuration and runbooks are prepared in the repository, but BINA is not deployed to a live server yet. A real domain, VPS access and a reviewed non-draft release are required to complete the live deployment. Do not put server passwords, private keys or production secrets into GitHub files or chat.

## BINA project information page

- Trilingual project information page source: [docs/project-site/index.html](docs/project-site/index.html)
- Standalone Render Blueprint: [render.project-info.yaml](render.project-info.yaml)
- Deployment instructions: [project information site deployment](docs/project-info-deployment.md)

## Temporary demo deployment

- Render Blueprint (temporary demo only): [`render.yaml`](render.yaml)
- Deployment and free-tier limitations: [Render demo deployment guide](docs/render-demo-deployment.md)
- Trilingual video scripts: [العربية](docs/demo-video-script-ar.md) · [English](docs/demo-video-script-en.md) · [Français](docs/demo-video-script-fr.md)

Current temporary demo instance:
- Frontend: https://bina-demo-ui-w6ym.onrender.com
- API readiness: https://bina-demo-api-w6ym.onrender.com/api/v1/health/ready
- The demo is not a production service. Its free PostgreSQL database is scheduled to expire on 6 January 2027 and has no managed backups. Use fictional records only; do not rely on this environment for permanent storage.
