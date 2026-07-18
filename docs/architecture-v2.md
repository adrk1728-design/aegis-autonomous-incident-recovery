# Aegis control-plane architecture

The existing Vercel dashboard remains the presentation layer. The Python control plane owns
incident contracts, persistent state, policy decisions, recovery execution and verification.
The existing n8n workflow can submit incidents as an integration adapter, but it is no longer the
only place where operational logic lives.

## Recovery lifecycle

1. FastAPI validates the incident and applies an idempotency key.
2. Deterministic rules classify known failure signals.
3. A policy gate either allows, pauses or blocks execution.
4. The executor calls only allowlisted actions.
5. The verifier checks HTTP status and the expected response schema.
6. SQLite persists the complete state and evidence timeline.
7. The dashboard consumes REST state and Server-Sent Events.

