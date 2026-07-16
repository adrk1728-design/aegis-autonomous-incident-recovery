# Aegis — Autonomous Incident Recovery Engine

Aegis is an n8n-powered reliability system for AI workflows and APIs. It receives a failure payload, validates the request, detects failure signals, diagnoses the likely root cause, scores severity, selects a guarded recovery policy and returns a structured incident report to a live dashboard.

## Architecture

```text
Vercel dashboard
      ↓
n8n production webhook
      ↓
Normalize → Validate → Detect → Diagnose → Score
      ↓
Recovery policy → Safe repair → Verify → Health score
      ↓
Structured incident report
```

## Capabilities

- Correlation ID generation
- Request contract validation
- Timeout and rate-limit detection
- Authentication and server failure detection
- Empty-response detection
- JSON and schema validation
- Response-quality risk detection
- Root-cause confidence scoring
- Severity scoring
- Guarded recovery strategy selection
- Safe schema repair and controlled fallback generation
- Recovery verification
- Health scoring and incident timeline

## Honest system behavior

Aegis does not pretend that every failure is automatically repaired. It clearly returns one of:

- `recovered`
- `recovery_planned`
- `escalation_required`

## Run locally without VS Code

Open PowerShell inside the extracted project folder:

```powershell
python -m http.server 3000
```

Then open `http://localhost:3000`.

## Push to GitHub

```powershell
cd "$env:USERPROFILE\Downloads\aegis-incident-recovery"
git init
git add .
git commit -m "Build Aegis autonomous incident recovery engine"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/aegis-incident-recovery.git
git push -u origin main
```

## Deploy to Vercel

Import the GitHub repository into Vercel. Use the **Other** framework preset. No build command is needed.

## Security

The current webhook is public for portfolio demonstration. Restrict n8n CORS to the final Vercel domain and add authentication/rate limiting before real production use. Never place private API keys in frontend JavaScript.
