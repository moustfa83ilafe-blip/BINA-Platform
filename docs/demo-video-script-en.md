# BINA Platform — Live Demonstration Video Script

**Target duration:** 7–9 minutes  
**Language:** English  
**Companion scripts:** Arabic and French.

## Purpose

Demonstrate an end-to-end facility-management workflow and accurately describe the current release. Record the actual running application. The in-app interface is currently Arabic; English and French narration/subtitles may accompany it, but must not imply that translated UI is already implemented. Do not fabricate screens or imply real customer deployments.

## Recording preparation

- Open the temporary demo at https://bina-demo-ui-w6ym.onrender.com in advance; free Render services may need time to wake after inactivity.
- Use fictional data only. Do not enter real personal or facility information.
- Three demo organizations exist in the current database. Verify the available account for each organization before recording; show only workflows that you have actually tested.
- Verify login, role permissions, and cross-tenant isolation in a suitable test environment. Avoid unnecessary destructive changes to shared demo records.
- The free PostgreSQL database is temporary, scheduled to expire on 6 January 2027, and has no managed backups. Do not store important files or claim a tested backup/restore process.
- Never show passwords, environment variables, personal notifications, or real customer information.
- Record in landscape 1080p, with readable browser zoom and a clean desktop.

## Scenes and narration

### Scene 1 — Introduction (0:00–0:35)
**On screen:** BINA title and application home.

**Narration:**  
“BINA is an Integrated Facility Management Platform. It brings buildings, spaces, assets, maintenance, work orders, inventory, and contracts into one digital workspace, helping organizations coordinate operations and make informed decisions.”

### Scene 2 — Sign-in and current interface (0:35–1:10)
**On screen:** Login page and current Arabic interface; sign in with a demo account.

**Narration:**  
“The current BINA application interface is in Arabic and includes role-based access. English and French project materials are being prepared; completing those two in-app interfaces remains part of the development roadmap.”

### Scene 3 — Organization one (1:10–2:00)
**On screen:** Noor dashboard, buildings list, building details and spaces.

**Narration:**  
“We begin with Noor Facilities. The dashboard summarizes operational indicators. We can then explore the organization’s buildings and spaces, providing a structured location context for assets and work.”

### Scene 4 — Assets and maintenance (2:00–3:00)
**On screen:** Open a fictional asset and a related maintenance request.

**Narration:**  
“Each asset has a record for its relevant information and status. When maintenance is needed, a request can be recorded and associated with a building or asset, with priority and status tracking.”

### Scene 5 — Work orders and inventory (3:00–4:10)
**On screen:** Work order, assignee and status; materials and inventory.

**Narration:**  
“Maintenance activities can be followed through work orders. Materials used can be recorded against inventory, supporting quantity and cost tracking where those workflows are enabled.”

### Scene 6 — Organizations two and three (4:10–5:30)
**On screen:** Sign out; sign in to Ofouq Services; show its data; repeat for Riyada Properties.

**Narration:**  
“Each organization operates within its own data scope. We now switch to Ofouq Services and then Riyada Properties. The buildings, assets, and requests shown belong to the organization currently signed in. This sequence must only be recorded after tenant-isolation tests pass.”

### Scene 7 — Roles, audit trail, and exports (5:30–6:35)
**On screen:** Users and roles, audit log, then an available report or CSV export.

**Narration:**  
“The platform includes user and role administration, an audit trail for supported operations, and permission-aware operational data exports.”

### Scene 8 — Closing (6:35–7:15)
**On screen:** Current Arabic interface and BINA title, with a trilingual closing slide if needed.

**Narration:**  
“BINA is a foundation for more integrated facility operations, designed to support multiple organizations. This is a temporary demonstration using fictional data, not a permanent production service. Continuous institutional operation requires acceptance testing, security review, durable hosting, and tested backup procedures.”

## Final quality checklist

- [ ] Every screen was captured from a working build.
- [ ] No personal data, passwords, or secrets are visible.
- [ ] All three tenants were tested with separate accounts.
- [ ] Cross-tenant access was tested and denied.
- [ ] Names, figures, and dates on screen were reviewed.
- [ ] The recorded application UI matches the current Arabic release; any English/French voice-over or subtitles do not imply translated in-app screens.
- [ ] The closing slide labels the data as fictional and the environment as a demo, not permanent production hosting.

## Accuracy note

Describe this as a “temporary multi-organization demonstration using fictional data,” not as a production deployment at real institutions. The current in-app UI is Arabic; English/French narration or subtitles do not mean those UI translations are complete. Only present features that have been verified in the running build.
