<p align="center">
  <img src="assets/aegis-banner.svg" alt="Aegis Autonomous Incident Recovery Engine" width="100%" />
</p>

<p align="center">
  <strong>Diagnose failures. Standardize recovery. Reduce manual incident triage.</strong>
</p>

<p align="center">
  <img alt="n8n" src="https://img.shields.io/badge/n8n-Workflow%20Automation-EA4B71?style=flat-square">
  <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-Backend%20Logic-F7DF1E?style=flat-square&logo=javascript&logoColor=111">
  <img alt="Vercel" src="https://img.shields.io/badge/Vercel-Deployment-000?style=flat-square&logo=vercel">
  <img alt="Status" src="https://img.shields.io/badge/status-working%20portfolio%20demo-76F7AE?style=flat-square">
</p>

## Overview

Aegis is a production-style incident analysis and recovery-planning system for AI workflows, APIs, and business automations.

It receives a structured failure payload, validates the request, detects common failure signals, identifies the likely root cause, calculates severity, selects a guarded recovery strategy, and returns a clear incident report through a live dashboard.

This project focuses on a problem companies repeatedly face: **technical failures consume engineering time before anyone can even decide what action to take.**

Aegis automates and standardizes that first stage of investigation.

## The business problem

When an API, AI assistant, or automation workflow fails, a team may need to:

- inspect raw logs,
- identify the failure category,
- estimate severity,
- decide whether retrying is safe,
- prepare an incident summary,
- and communicate the next action.

Doing this manually for every incident is slow and inconsistent.

Aegis turns an unstructured failure into a repeatable operational report.

## What the company receives

For every valid incident, Aegis returns:

- a unique incident ID,
- detected failure category,
- plain-English root cause,
- confidence score,
- severity and health score,
- guarded recovery strategy,
- recommended actions,
- recovery status,
- execution timeline,
- and next action.

Aegis does **not** falsely claim every failure has been repaired. It distinguishes between:

```text
recovered
recovery_planned
escalation_required
```

## Architecture

<p align="center">
  <img src="assets/aegis-architecture.svg" alt="Aegis execution architecture" width="100%" />
</p>

The architecture deliberately combines deterministic validation and guardrails with automated incident classification.

Safety-sensitive decisions such as retry limits, severity scoring, schema verification, and escalation rules remain explicit and testable.

## Key capabilities

### Incident intake and validation

- Production POST webhook
- Correlation ID generation
- Environment and metadata support
- Payload normalization
- Structured validation errors

### Failure detection

Aegis detects signals associated with:

- timeouts,
- high latency,
- rate limits,
- authentication failure,
- upstream server failure,
- invalid requests,
- empty responses,
- malformed JSON,
- schema mismatch,
- and response-quality risk.

### Root-cause and severity analysis

The engine returns:

- a normalized failure category,
- a readable root-cause explanation,
- diagnosis confidence,
- severity score,
- and severity level.

### Guarded recovery planning

Supported strategies include:

- bounded exponential backoff,
- timeout retry and fallback,
- safe schema repair,
- controlled fallback response,
- circuit-breaker recommendation,
- request correction,
- credential escalation,
- human verification,
- and manual investigation.

### Safe repair support

The workflow can safely handle limited repair operations, including:

- extracting valid JSON from wrapped output,
- inserting missing nullable schema fields,
- and generating a controlled fallback for empty responses.

It does not modify infrastructure, rotate credentials, delete data, or perform destructive production actions.

## Example company scenario

A customer-facing AI checkout assistant begins returning HTTP `429` errors with latency above nine seconds.

Without Aegis, an engineer manually checks the provider, confirms that the request is rate-limited, identifies the retry policy, and writes a summary.

With Aegis:

1. The incident enters the production webhook.
2. The payload is normalized and validated.
3. Rate-limit and timeout signals are detected.
4. Severity is calculated from environment, status, latency, and response state.
5. A bounded exponential-backoff strategy is selected.
6. The system produces recommended actions and a structured report.
7. The dashboard presents the result to the operator.

This does not eliminate engineering judgment. It removes repetitive first-pass analysis and gives the engineer a consistent starting point.

## Example request

```json
{
  "service": "checkout-ai-assistant",
  "environment": "production",
  "statusCode": 429,
  "latencyMs": 9200,
  "errorMessage": "Rate limit exceeded after upstream timeout",
  "responseBody": "",
  "expectedSchema": ["answer", "confidence"],
  "attempt": 1
}
```

## Example result

```json
{
  "status": "recovery_planned",
  "category": "rate_limit",
  "confidencePercent": 97,
  "severity": {
    "score": 80,
    "level": "critical"
  },
  "strategy": "bounded_exponential_backoff",
  "health": {
    "before": 20,
    "after": 43,
    "improvement": 23,
    "grade": "D"
  }
}
```

## Practical use cases

- AI assistant reliability workflows
- API incident triage
- n8n workflow failure analysis
- Customer-support automation fallbacks
- Internal incident-report generation
- Engineering and operations handoff
- Pre-escalation analysis
- Workflow health dashboards

## Technology stack

| Layer | Technology |
|---|---|
| Workflow orchestration | n8n |
| Backend logic | JavaScript |
| API | n8n production webhook |
| Frontend | HTML, CSS, JavaScript |
| Version control | Git and GitHub |
| Deployment | Vercel |
| Testing | PowerShell and curl |

## V2: executable recovery control plane

The repository now includes a Python control plane that turns the original incident-planning
workflow into a verifiable recovery loop.

The V2 backend provides:

- strict Pydantic incident contracts,
- SQLite persistence and idempotency protection,
- deterministic failure diagnosis,
- policy-based execution gates,
- bounded retry, JSON repair, schema repair, and controlled fallback actions,
- human approval for medium-risk recovery,
- independent post-action verification,
- Server-Sent Events for live timelines,
- an intentionally unstable demo API,
- automated tests and GitHub Actions CI,
- and Docker Compose for a repeatable local demonstration.

The LLM is deliberately not allowed to execute arbitrary tools. Every automated recovery maps to
a named, validated Python action. Authentication, credential, infrastructure, destructive and
unknown failures are escalated instead of guessed.

### Run the complete recovery demo

```bash
docker compose up --build
```

Submit the rate-limit scenario:

```bash
curl -X POST http://localhost:8000/v1/incidents \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: aegis-demo-1" \
  --data-binary @scenarios/rate-limit.json
```

The unstable service returns HTTP 429 twice. Aegis applies bounded backoff, succeeds on the third
attempt, verifies the expected response schema, and only then records the incident as `recovered`.

Interactive API documentation is available at `http://localhost:8000/docs`.

See [the V2 architecture](docs/architecture-v2.md) and
[the safety model](docs/safety-model.md) for the execution boundaries.

## Project structure

```text
aegis-incident-recovery/
├── assets/
│   ├── aegis-banner.svg
│   └── aegis-architecture.svg
├── workflow/
│   └── Aegis_Autonomous_Incident_Recovery_Engine.json
├── backend/
│   ├── src/aegis/
│   └── tests/
├── demo/
│   └── unstable_api/
├── scenarios/
├── docs/
├── docker-compose.yml
├── app.js
├── index.html
├── styles.css
├── sample-payload.json
├── vercel.json
├── README.md
├── LICENSE
└── .gitignore
```

## Run locally

```powershell
py -m http.server 3000
```

Open:

```text
http://localhost:3000
```

## Import the n8n workflow

1. Open n8n.
2. Create a workflow.
3. Select **Import from File**.
4. Import `workflow/Aegis_Autonomous_Incident_Recovery_Engine.json`.
5. Review the webhook configuration.
6. Publish the workflow.
7. Replace the webhook URL in `app.js` for your environment.

## Current limitations

This version:

- does not modify production infrastructure,
- does not rotate credentials,
- does not automatically repair every incident,
- does not persist historical incidents,
- does not include organization authentication,
- and is not a replacement for a full observability platform.

These limitations are stated intentionally. Credible engineering means clearly separating what works today from what belongs on the roadmap.

## Roadmap

- Persistent incident database
- Historical analytics
- Slack, Teams, and email escalation
- Authentication and API rate limiting
- Provider fallback execution
- PDF incident reports
- AI-assisted postmortems
- Cost-impact estimation
- Multi-workflow monitoring
- Role-based dashboards

## What this project demonstrates

- Workflow architecture
- API integration
- Reliability-oriented automation
- Incident classification
- Defensive validation
- Recovery guardrails
- Frontend/backend integration
- Git-based delivery
- Deployment-ready packaging

## Author

**Adarsh Shukla**  
AI Developer focused on LLM applications, AI agents, automation workflows, APIs, and production debugging.
