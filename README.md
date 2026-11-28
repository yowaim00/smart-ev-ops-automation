# Smart EV Fleet Recovery & Operations Automation Suite

![Type](https://img.shields.io/badge/Classification-Simulated%20System%20Prototype-f59e0b?style=flat-square)
![Engine](https://img.shields.io/badge/Orchestration-n8n%205--Workflow%20Suite-6366f1?style=flat-square)
![AI](https://img.shields.io/badge/AI-Google%20Gemini-8b5cf6?style=flat-square)
![Storage](https://img.shields.io/badge/State-Google%20Sheets%20%2B%20Data%20Tables-10b981?style=flat-square)

> **Scope Note:** This is a **simulated operational prototype** modeled around unit-economics bottlenecks in Indian 2-wheeler EV fleet leasing (Kapashera & Gurugram hubs). Synthetic fleet CSV datasets are used, and external IoT immobilizer lock / WhatsApp dispatch actions are ready for live API credentials.

## Business Problem

Last-mile 2-wheeler EV rental operations lose fleet utilization and working capital when overdue riders slip between hub-specific spreadsheets, field runners receive duplicate dispatches on overlapping days, and managers lack a closed loop linking field recovery back to central idle fleet inventory.

## Solution Architecture

```mermaid
flowchart LR
  A["Schedule / Manual Trigger"] --> B["Read Multi-Hub Google Sheets"]
  B --> C["Query Recovery Cases & Runners (n8n Data Tables)"]
  C --> D["Enforce Cooldown TTL & SLA Escalation"]
  D --> E["Gemini: Draft Hinglish WhatsApp Outreach"]
  E --> F["Dispatch Daily Ops Email Packet"]
  G["GET /webhook/recovery-console"] --> H["Mobile-First Field Runner Console SPA"]
  H --> I["POST /webhook/recovery-console/action"]
  I --> J["Sync Recovery Case + Release EV in Sheets"]
  F -. "Unhandled Error" .-> ERR["Shared Error Trigger -> Table + Ops Email"]
```

## Included Workflows (`/workflows`)

1. **`01-delinquent-recovery-runner-dispatch.json`** — Reads multi-hub ledgers, enforces cooldowns & SLA rules inside `Recovery Cases` Data Table, balances active workload across `Field Runners`, drafts Hinglish WhatsApp outreach via Gemini, and dispatches Ops packets.
2. **`02-runner-console-spa-and-field-actions.json`** — Serves the interactive Runner Console (`GET /webhook/recovery-console`) and processes atomic field actions (`AUTHORIZE_IOT_LOCK`, `MARK_RECOVERED`, `LOG_PAYMENT`, `REASSIGN_RUNNER`) with bidirectional Data Table and Google Sheets sync.
3. **`03-daily-multi-hub-command-center.json`** — Executive morning fleet briefing combining inventory, driver roster, and 7-day hub KPIs via Gemini HTML summaries.
4. **`04-shared-recovery-error-handler.json`** — Shared `Error Trigger` handler writing failing workflow/node/execution metadata into `Recovery Errors` Data Table and emailing Ops.
5. **`05-ev-fleet-inspection-defect-triage.json`** — Ground EV safety inspection webhook/form triaging scooter defects with Gemini and flagging unsafe units.

## Screenshot

![Smart EV Field Recovery Console](./screenshots/smart-ev-console.png)

## Tech Stack

- **Workflow Engine:** n8n (Webhook nodes, Respond to Webhook, Schedule triggers, Error Trigger, n8n Data Tables)
- **LLM Layer:** Google Gemini (Hinglish WhatsApp outreach copy & multi-hub executive summary)
- **Persistence:** n8n Data Tables (`Recovery Cases`, `Field Runners`, `Recovery Errors`) + Google Sheets OAuth2
- **Frontend SPA:** Responsive HTML/Tailwind/Alpine runner interface served directly from n8n
- **Notifications:** Gmail OAuth2

## Setup & Installation

1. Create three n8n Data Tables (`Recovery Cases`, `Field Runners`, `Recovery Errors`) or adjust the table placeholders in `/workflows/*.json`.
2. Configure OAuth/API credentials inside n8n (`googleSheetsOAuth2Api`, `gmailOAuth2`, `googlePalmApi`).
3. Import all JSON files from `/workflows/` into your n8n instance and re-bind credential references and Google Sheet IDs (placeholders mark exact locations).
4. Activate **`04-shared-recovery-error-handler.json`** first, then assign its workflow ID under Workflow Settings -> Error Workflow for the remaining workflows.
5. Optionally seed a fresh synthetic CSV set via `python data/generate_data.py`.

## Known Limitations & Future Improvements

- Synthetic Delhi NCR dummy datasets are included (`data/*.csv`); phone numbers are masked for privacy.
- IoT lock authorization updates operational state flags ready to wire to a live telematics vendor API.
- Adding webhook HMAC verification would harden mobile runner endpoints for public internet exposure.
