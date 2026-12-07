# BINA — Committee and Production Readiness Checklist

Use this checklist to distinguish committee-demo preparation from approval for real production use. Mark an item complete only after performing and verifying the test.

## 1. Committee demo preparation
- [ ] Start the demo application in an isolated test environment.
- [ ] Create a demo administrator through the secure bootstrap process; never share its password.
- [ ] Confirm the dashboard loads without errors.
- [ ] Demonstrate a sample building, space and asset.
- [ ] Create a sample maintenance request linked to the building/asset.
- [ ] Create a work order, assign it and change its status.
- [ ] Record sample material usage and verify stock and cost updates.
- [ ] Demonstrate contracts, users and roles.
- [ ] Demonstrate notifications, audit history, attachments and CSV export.
- [ ] Prepare a screen recording as a fallback if the live demo or network fails.
- [ ] Use fictional data only; do not display real personal or facility information.

## 2. Technical release verification
- [ ] Backend tests pass against PostgreSQL.
- [ ] Frontend build and tests pass.
- [ ] Docker Compose validation and container smoke tests pass.
- [ ] Review npm dependency audit findings and remediate high/critical issues.
- [ ] Test each role, including attempts to access another organization's data.
- [ ] Test attachment upload/download, size limits and allowed file types.
- [ ] Test inventory deduction and material edit/deletion with cost reconciliation.
- [ ] Perform a real backup and restore rehearsal in an isolated environment.
- [ ] Review secrets, CORS, HTTPS and firewall configuration.

## 3. Public production launch requirements
- [ ] Select and secure a Linux VPS.
- [ ] Register a domain and configure DNS and HTTPS.
- [ ] Set unique production secrets outside the Git repository.
- [ ] Complete an independent security review and user acceptance testing.
- [ ] Define privacy, data-retention, support and update policies.
- [ ] Document incident response and service recovery procedures.

## Current release scope
The current interface is Arabic. Do not describe English and French interfaces as complete until implemented and tested inside the application. IoT, billing and external messaging are future items unless working integrations have been implemented and tested.

**Release rule:** Source code existing in the repository is not sufficient evidence of completion; execute and record each test.