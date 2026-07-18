from fastapi import FastAPI, Response

app = FastAPI(title="Aegis Unstable Demo API")
attempts = {"rate_limit": 0, "timeout": 0}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/reset")
async def reset() -> dict[str, str]:
    attempts.update(rate_limit=0, timeout=0)
    return {"status": "reset"}


@app.get("/unstable/rate-limit")
async def rate_limit(response: Response) -> dict[str, object]:
    attempts["rate_limit"] += 1
    if attempts["rate_limit"] < 3:
        response.status_code = 429
        return {"error": "rate_limit", "attempt": attempts["rate_limit"]}
    return {"answer": "The upstream service recovered.", "confidence": 0.99}


@app.get("/unstable/server-error")
async def server_error(response: Response) -> dict[str, str]:
    response.status_code = 503
    return {"error": "upstream_unavailable"}

