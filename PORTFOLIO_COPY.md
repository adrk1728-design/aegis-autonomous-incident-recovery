# Portfolio copy — Aegis

## Project card title

Aegis — Autonomous Incident Recovery Engine

## One-line description

A production-style n8n system that diagnoses AI and API failures, calculates severity, recommends guarded recovery strategies, and presents structured incident reports through a live dashboard.

## Short card description

Aegis automates the repetitive first stage of incident investigation for AI workflows, APIs, and business automations. It validates failure payloads, detects root causes, scores severity, selects safe recovery policies, and returns an explainable operational report.

## Business value section

### The problem

Teams lose time manually investigating recurring automation failures such as rate limits, timeouts, authentication errors, malformed responses, and broken API integrations.

### The solution

Aegis converts raw incident data into a consistent report containing root cause, confidence, severity, recovery strategy, recommended actions, system health, and escalation status.

### Business impact

- Reduces repetitive manual triage
- Accelerates the first stage of incident investigation
- Standardizes recovery recommendations
- Improves engineering and operations handoffs
- Makes automation failures easier for non-technical stakeholders to understand
- Creates a reusable foundation for company-specific reliability workflows

## Detailed case-study text

Aegis was designed around a common operational problem: automation systems often fail in predictable ways, but teams still repeat the same investigation process manually.

The solution uses an n8n production webhook to receive incident data from an AI assistant, API, or automation workflow. The payload is validated and normalized before the workflow detects failure signals such as latency, HTTP status, empty responses, malformed JSON, schema mismatch, and authentication problems.

The engine then classifies the likely root cause, calculates incident severity, selects a guarded recovery policy, verifies whether a safe local repair is possible, and generates a structured report for the operator.

The project deliberately avoids misleading claims. Aegis distinguishes between incidents that were recovered, incidents for which a recovery plan was created, and incidents that require human escalation.

This architecture can be customized for customer support systems, internal automations, AI assistants, scheduled workflows, and API-dependent business processes.

## Stack

n8n · JavaScript · Webhooks · HTML/CSS · GitHub · Vercel · Reliability Automation

## Suggested buttons

Live Demo
View GitHub
Explore Architecture

## Suggested portfolio tags

n8n
Automation
API Integration
Reliability Engineering
Incident Management
JavaScript
Production Debugging
