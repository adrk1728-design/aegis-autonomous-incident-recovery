# Aegis safety model

Aegis separates diagnosis from execution. Probabilistic reasoning may explain evidence, but it
cannot directly invoke a recovery action.

## Execution rules

- Every executable strategy maps to a named, allowlisted Python function.
- Inputs are validated through Pydantic before orchestration begins.
- Authentication, credential, destructive, infrastructure and unknown failures are blocked.
- Retry actions have a fixed attempt budget and timeout.
- Medium- and high-risk actions pause for explicit approval.
- Idempotency keys prevent duplicate recovery execution.
- A successful action is not a successful incident until independent verification passes.
- Every state transition is persisted in an append-only incident timeline.

## Explicit exclusions

Aegis does not rotate secrets, delete data, execute arbitrary shell commands, mount the Docker
socket, modify infrastructure, or claim that every incident can be repaired automatically.

