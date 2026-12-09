# BINA — Executive Project Brief

**Name:** BINA  
**Category:** Integrated Facility Management Platform delivered through a SaaS model.

## Concept
BINA brings buildings, spaces, assets, maintenance, work orders, inventory, contracts and users into one connected operational platform instead of relying on scattered spreadsheets, messages and paper records.

## Need and solution
Facility owners and operators need a unified view of their facilities and assets, as well as traceable maintenance workflows, teams, materials and costs. BINA provides a connected operational database, defined workflows, dashboards, role-based access and an audit trail.

## Main modules
1. Organizations, users and roles.
2. Buildings and spaces.
3. Asset register, condition and warranty information.
4. Maintenance requests, work orders and assignment.
5. Inventory and work-order materials with cost linkage.
6. Contracts, attachments and notifications.
7. Dashboards, audit history and data export.

## Added value
- Better visibility into facility operations.
- Traceable maintenance from request to completion.
- Less fragmented information and clearer accountability.
- Linkage between consumed materials, work orders and costs.
- Multi-organization architecture suitable for subscription-based service delivery.

## Technology
React/TypeScript frontend, FastAPI services, PostgreSQL database, JWT authentication, Alembic migrations, CI tests and Docker containers. The current user interface is Arabic with right-to-left layout.

## Current status
The repository contains a functional application, operational modules and automated tests. A previous GitHub Actions run passed backend, frontend and container checks; a later documentation-triggered run was cancelled and must not be described as a successful run. A temporary public demo is currently hosted on Render: frontend https://bina-demo-ui-w6ym.onrender.com and API readiness https://bina-demo-api-w6ym.onrender.com/api/v1/health/ready. This is a test/demo environment, not a commercial production release. Its free PostgreSQL database is scheduled to expire on 6 January 2027 and has no managed backups. A production launch still requires durable hosting, a domain, secure environment configuration, acceptance testing and an independent security review.

## Roadmap
- Complete English and French user interfaces.
- Pilot with a beneficiary organization and refine workflows.
- Optional integration with building systems and IoT sensors.
- Advanced analytics and intelligent alerts.
- Subscription services, technical support, training and enterprise integrations.

**Vision:** Move facility management from fragmented, reactive follow-up to unified, measurable and data-driven operations.