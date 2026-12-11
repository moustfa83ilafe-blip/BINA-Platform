# BINA demo deployment without a VPS or custom domain

This repository includes a Render Blueprint in `render.yaml` for a temporary, public demonstration environment. It is not a production deployment.

## What it creates

- `bina-demo-ui`: static React/Vite frontend.
- `bina-demo-api`: FastAPI Docker web service.
- `bina-demo-db`: PostgreSQL 16 database.
- A one-time initial deployment hook that creates three fictional organizations, separate administrator accounts, and sample building, space, asset, maintenance, work-order, inventory, material, and contract records.
- HTTPS and provider-managed `onrender.com` addresses; no custom domain is required.

The current deployed service addresses are `https://bina-demo-ui-w6ym.onrender.com` (frontend) and `https://bina-demo-api-w6ym.onrender.com` (API). The Blueprint pins CORS, the frontend API URL and Content-Security-Policy to the current hostnames; if a future recreation assigns different hostnames, update all three values before testing and redeploy the frontend.

## Important free-plan limitations

Render's free web services spin down after 15 minutes without inbound traffic and may take about a minute to start again. Their local filesystem is ephemeral. Free Render Postgres is limited to 1 GB, expires 30 days after creation, and has no backups. Free services are for testing and previews, not production.

Therefore:
- Use fictional demo records only.
- Attachment contents are stored in PostgreSQL, not the API's ephemeral local filesystem. However, the free database has no managed backups and is temporary, so attachments and records can be lost when the database expires. Do not upload important files.
- Do not store customer, employee, financial, or operational data.
- Do not treat this environment as an always-on multi-tenant service.
- Export or discard demo data before the database expiration date.
- The API's generated JWT secret is managed by Render; never copy it into source control or chat.

## Optional notification email (HTTPS)

The demo keeps in-app notifications enabled independently of email delivery. Render Free blocks outbound SMTP, so use an HTTPS email API rather than Gmail SMTP.

For Brevo, configure these variables on the API web service only after an authorized adult has created/verified the provider account and the sender identity:
- `EMAIL_PROVIDER=brevo`
- `BREVO_API_KEY` (secret; enter only in Render's secret environment-variable field)
- `BREVO_SENDER_EMAIL` (the exact sender address verified in Brevo)
- `BREVO_SENDER_NAME=BINA Platform`
- `EMAIL_API_TIMEOUT_SECONDS=10`

Do not put API keys in GitHub, source files, screenshots, or chat. Keep `EMAIL_PROVIDER=disabled` until the provider account and sender verification are complete. **Important when no custom domain is available:** Brevo allows sender email verification, but free email domains such as Gmail cannot be authenticated with DKIM/DMARC; Brevo may replace the From address with a Brevo-managed domain, and major mailbox providers may filter or reject unauthenticated mail. Treat this as a limited demonstration path, not reliable branded production email. A domain owned and controlled by the project is needed for proper authentication and a stable BINA sender identity. The code sends to each active tenant user's own stored email address; it does not redirect all tenants to one global mailbox. A failed email attempt does not undo the in-app notification.

## Deployment steps

1. Have an authorized adult create and manage the hosting account and review the provider's terms and any billing prompts. Do not share passwords, one-time codes, payment details, or secret environment values in chat.
2. In Render, create a new Blueprint and connect the GitHub repository `moustfa83ilafe-blip/BINA-Platform`.
3. Select the branch containing this Blueprint after its pull request is reviewed and merged.
4. During Blueprint creation, provide three different temporary passwords for the secret variables `DEMO_NOOR_ADMIN_PASSWORD`, `DEMO_OFOQ_ADMIN_PASSWORD`, and `DEMO_RIYADA_ADMIN_PASSWORD`. Each must be at least 14 characters. Do not reuse personal passwords.
5. Review the resources before confirming creation. The database is free but temporary; do not approve any paid resource if the goal is a no-cost demo.
6. Wait for the API and frontend deployments to finish. Check the API health endpoint:
   `https://bina-demo-api-w6ym.onrender.com/api/v1/health/ready`
7. Open the frontend:
   `https://bina-demo-ui-w6ym.onrender.com`
8. The API's one-time initial deployment hook creates the fictional tenants and sample records. The login emails are `admin.noor@example.com`, `admin.ofouq@example.com`, and `admin.riyada@example.com`. The passwords are the ones entered into the secret prompts; they are not written to Git or printed in logs.
9. Verify login, tenant isolation, role permissions, and CRUD workflows for each tenant before recording. If the initial hook fails, inspect the deployment logs and fix the cause before attempting a controlled rerun; do not manually create duplicate records.
10. Capture the Arabic, English, and French walkthroughs from the working demo, and label the environment and records as fictional demonstration data.

## Current deployment status

The current demo is already deployed and available at `https://bina-demo-ui-w6ym.onrender.com`; API readiness is checked at `https://bina-demo-api-w6ym.onrender.com/api/v1/health/ready`. The PostgreSQL database is on Render's free plan and is scheduled to expire on 6 January 2027. Free Postgres has no managed backups, so this environment is for temporary demonstrations only and must not hold real customer or operational data. The GitHub CI workflow validates code, migrations and containers; it does not validate the live Render deployment. Re-test the live demo separately before each presentation.
