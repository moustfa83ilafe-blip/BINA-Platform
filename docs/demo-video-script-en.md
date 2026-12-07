# BINA Platform — Live Demonstration Video Script

**Target duration:** 7–9 minutes  
**Language:** English  
**Companion scripts:** Arabic and French.

## Purpose

Demonstrate an end-to-end facility-management workflow and the multi-organization, multilingual concept. Record the actual running application. Do not fabricate screens or imply real customer deployments.

## Recording preparation

- Use an isolated demo environment and fictional data only.
- Prepare three demo tenants: Noor Facilities, Ofouq Services, and Riyada Properties. Suggested codes: NOOR-DEMO, OFOQ-DEMO, RIYADA-DEMO.
- Create a separate administrator account for each tenant. Show a platform-operator account only if that role exists and has been tested.
- Add at least one building, asset, maintenance request, work order, and inventory item per tenant.
- Verify login, role permissions, and cross-tenant isolation before recording.
- Never show passwords, environment variables, personal notifications, or real customer information.
- Record in landscape 1080p, with readable browser zoom and a clean desktop.

## Scenes and narration

### Scene 1 — Introduction (0:00–0:35)
**On screen:** BINA title and application home.

**Narration:**  
“BINA is an Integrated Facility Management Platform. It brings buildings, spaces, assets, maintenance, work orders, inventory, and contracts into one digital workspace, helping organizations coordinate operations and make informed decisions.”

### Scene 2 — Sign-in and language (0:35–1:10)
**On screen:** Login page; switch between Arabic, English, and French; sign in with a demo account.

**Narration:**  
“BINA supports Arabic, English, and French, with an appropriate interface direction for each language. Users access only the functions and records permitted by their assigned roles.”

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
**On screen:** Three language options and BINA title.

**Narration:**  
“BINA is a foundation for more integrated facility operations, designed to support multiple organizations. This is a demonstration using fictional data. Continuous institutional operation requires completion of acceptance testing, security review, hosting, and backup procedures.”

## Final quality checklist

- [ ] Every screen was captured from a working build.
- [ ] No personal data, passwords, or secrets are visible.
- [ ] All three tenants were tested with separate accounts.
- [ ] Cross-tenant access was tested and denied.
- [ ] Names, figures, and dates on screen were reviewed.
- [ ] Arabic, English, and French versions or separate voice-over/subtitle tracks are prepared.
- [ ] The closing slide labels the data as fictional and the environment as a demo, not permanent production hosting.

## Accuracy note

Describe this as a “multi-organization demonstration using fictional data,” not as a live deployment at real institutions. Only present features that have been verified in the running build.
