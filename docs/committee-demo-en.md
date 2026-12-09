# BINA — Evaluation Committee Demo Guide

## 1. Project overview
BINA is an integrated digital platform for facility management and operations. It brings buildings, spaces, assets, maintenance, work orders, inventory, contracts and users into one system. It is intended for facility owners, facility managers, engineering teams and technical teams.

## 2. The problem
Facility information is often spread across spreadsheets, messages and separate registers. This makes it difficult to monitor asset condition, respond to maintenance requests, track spare parts and costs, and identify responsibility. BINA provides a unified operational record and connected, traceable workflows.

## 3. Suggested live walkthrough (8–10 minutes)
Use fictional test data only. Do not enter personal or real facility data in front of the committee.

1. **Login and dashboard:** Sign in with a demo administrator account created through the secure bootstrap process. Show indicators for buildings, assets, maintenance requests, work orders, inventory and contracts.
2. **Buildings and spaces:** Open the building register and show how spaces are associated with a building.
3. **Assets:** Add a sample asset, such as an air-conditioning unit or pump, with an asset code, location, condition and warranty details.
4. **Maintenance:** Create a sample maintenance request, link it to a building and asset, and set its priority.
5. **Work order:** Show how the request is followed through a work order, with an assignee, status and schedule.
6. **Inventory and materials:** Show a sample stock item and record its use on a work order. Explain that the system validates available quantity and updates stock and cost together.
7. **Contracts and users:** Show contract records and user/role administration.
8. **Traceability and reports:** Finish with audit history, notifications, attachments and CSV export.

Only demonstrate steps that have been tested in the actual demo environment. If no database or demo account is ready, use screenshots or a screen recording; do not claim a live system is running.

## 4. Differentiators
- Connected workflow from facility and asset to maintenance request, work order, materials and cost.
- Multi-organization design with application- and database-level tenant scoping.
- Role-based access, authentication and operational audit history.
- Private attachments, notifications and data export.
- Scalable web/API/relational-database architecture.

## 5. Technology
- **Frontend:** React, TypeScript and Vite; current interface is Arabic and RTL.
- **Backend:** Python and FastAPI.
- **Database:** PostgreSQL with Alembic schema migrations.
- **Security:** JWT authentication, password hashing, authorization checks and organization scoping.
- **Operations:** Docker Compose, Nginx and Caddy HTTPS configuration for production deployment.

## 6. Business model
BINA can be offered as a SaaS subscription, with tiers based on buildings, assets, users and enabled modules. Future services may include configuration, data migration, training, technical support and integrations with sensor and maintenance systems.

## 7. Delivered versus planned
**Present in the repository:** Arabic web application, API, database migrations, authentication, user management, operational modules, automated tests and deployment/container configuration.

**Before public commercial operation:** deploy to a VPS, connect a domain, configure production secrets, complete user acceptance and security reviews, and rehearse backup restoration. A complete multilingual interface, IoT integrations, billing and messaging are not claimed as delivered features.

## 8. Expected committee questions
**Is BINA only a maintenance system?** No. Maintenance is one part of a broader facility-management workflow covering buildings, spaces, assets, inventory, contracts and operational resources.

**How is organizational data protected?** The design uses multiple organizations, authentication, role-based permissions and organization-scoped access. An independent security review is still required before production approval.

**Does it currently use IoT devices?** The architecture can be extended to connect sensors and building systems through integrations. Do not describe IoT integration as implemented unless a connected device and documented test exist.

**Is it currently live on the internet?** Yes. A temporary public demo is available at https://bina-demo-ui-w6ym.onrender.com, with the API at https://bina-demo-api-w6ym.onrender.com. It is not a commercial production release; free services may sleep when idle, and the free database is scheduled to expire on 6 January 2027 with no managed backups. Re-test login and every intended workflow before the committee presentation, and use fictional demo data only.

**What comes next?** Complete English and French interfaces, expand analytics, add IoT integrations, improve field-team workflows and run a pilot with a beneficiary organization.

## 9. Project links
- Repository: https://github.com/moustfa83ilafe-blip/BINA-Platform
- Pull request: https://github.com/moustfa83ilafe-blip/BINA-Platform/pull/1
- Actions: https://github.com/moustfa83ilafe-blip/BINA-Platform/actions