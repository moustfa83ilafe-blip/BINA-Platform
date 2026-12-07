# BINA demo deployment without a VPS or custom domain

This repository includes a Render Blueprint in `render.yaml` for a temporary, public demonstration environment. It is not a production deployment.

## What it creates

- `bina-demo-ui`: static React/Vite frontend.
- `bina-demo-api`: FastAPI Docker web service.
- `bina-demo-db`: PostgreSQL 16 database.
- HTTPS and provider-managed `onrender.com` addresses; no custom domain is required.

The Blueprint pins the API CORS origin and frontend API URL to the service names configured in the file. If the provider assigns different hostnames, update both values in the Render service settings before testing.

## Important free-plan limitations

Render's free web services spin down after 15 minutes without inbound traffic and may take about a minute to start again. Their local filesystem is ephemeral. Free Render Postgres is limited to 1 GB, expires 30 days after creation, and has no backups. Free services are for testing and previews, not production.

Therefore:
- Use fictional demo records only.
- Do not upload important attachments; local uploads can disappear after a restart, spin-down, or redeploy.
- Do not store customer, employee, financial, or operational data.
- Do not treat this environment as an always-on multi-tenant service.
- Export or discard demo data before the database expiration date.
- The API's generated JWT secret is managed by Render; never copy it into source control or chat.

## Deployment steps

1. Have an authorized adult create and manage the hosting account and review the provider's terms and any billing prompts. Do not share passwords, one-time codes, payment details, or secret environment values in chat.
2. In Render, create a new Blueprint and connect the GitHub repository `moustfa83ilafe-blip/BINA-Platform`.
3. Select the branch containing this Blueprint after its pull request is reviewed and merged.
4. Review the resources before confirming creation. The database is free but temporary; do not approve any paid resource if the goal is a no-cost demo.
5. Wait for the API and frontend deployments to finish. Check the API health endpoint:
   `https://bina-demo-api.onrender.com/api/v1/health/ready`
6. Open the frontend:
   `https://bina-demo-ui.onrender.com`
7. Create demo tenants using the trusted operator provisioning script described in the main deployment guide. Use fictional organization details and separate admin accounts. Never put demo passwords in this repository.
8. Verify login, tenant isolation, role permissions, and CRUD workflows for each tenant before recording.
9. Capture the Arabic, English, and French walkthroughs from the working demo, and label the environment and records as fictional demonstration data.

## Current deployment status

Adding this Blueprint does not create a Render account, provision cloud resources, deploy the application, or create tenant accounts. Those actions require an authorized account holder to approve the Blueprint in the hosting dashboard. The repository's GitHub CI checks do not validate a live Render deployment.
