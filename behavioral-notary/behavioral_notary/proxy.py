"""
HTTP proxy server — zero-code-change integration.

Point your agent at http://localhost:8765 instead of its memory API.
Every write operation is intercepted, notarised, and forwarded.

Usage:
    uvicorn behavioral_notary.proxy:app --port 8765

Or programmatically:
    from behavioral_notary.proxy import make_app
    app = make_app(upstream="https://cathedral-ai.com", agent_id="my-agent",
                   storage="receipts.jsonl", key_path="notary.key.pem")

Environment variables (override with constructor args):
    NOTARY_UPSTREAM   upstream memory API base URL
    NOTARY_AGENT_ID   agent identifier
    NOTARY_STORAGE    path to receipt file
    NOTARY_KEY_PATH   path to signing key PEM

Write operations (methods that mutate memory):
    POST, PUT, PATCH, DELETE  → intercepted and notarised
    GET, HEAD, OPTIONS        → forwarded transparently (no receipt)
"""
import os
import httpx

try:
    from fastapi import FastAPI, Request, Response
    from fastapi.responses import JSONResponse
    _FASTAPI = True
except ImportError:
    _FASTAPI = False

from .notary import Notary


_WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}

# Paths that mutate memory on Cathedral (expand for other providers)
_WRITE_PATHS = {
    "/remember", "/memories", "/snapshot", "/compact",
    "/memories/compact", "/goals",
}


def _is_write(method: str, path: str) -> bool:
    if method.upper() not in _WRITE_METHODS:
        return False
    # match any path segment
    return any(seg in path for seg in _WRITE_PATHS)


def _operation_from(method: str, path: str) -> str:
    if method == "DELETE":
        return "delete"
    if "compact" in path or "snapshot" in path:
        return method.lower()
    if method in ("PUT", "PATCH"):
        return "update"
    return "store"


def make_app(
    upstream: str = "",
    agent_id: str = "",
    storage: str = "",
    key_path: str = "",
) -> "FastAPI":
    if not _FASTAPI:
        raise ImportError("pip install fastapi uvicorn httpx")

    _upstream  = upstream  or os.environ.get("NOTARY_UPSTREAM", "")
    _agent_id  = agent_id  or os.environ.get("NOTARY_AGENT_ID", "proxy-agent")
    _storage   = storage   or os.environ.get("NOTARY_STORAGE", "receipts.jsonl")
    _key_path  = key_path  or os.environ.get("NOTARY_KEY_PATH", "notary.key.pem")

    if not _upstream:
        raise ValueError("Set NOTARY_UPSTREAM or pass upstream=")

    notary = Notary(agent_id=_agent_id, storage=_storage, key_path=_key_path)
    app = FastAPI(title="Behavioral Notary Proxy")

    @app.api_route("/{path:path}", methods=["GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS"])
    async def proxy(request: Request, path: str):
        body = await request.body()
        headers = dict(request.headers)
        headers.pop("host", None)

        url = _upstream.rstrip("/") + "/" + path
        if request.url.query:
            url += "?" + request.url.query

        # forward to upstream
        async with httpx.AsyncClient(timeout=30) as client:
            upstream_resp = await client.request(
                method=request.method,
                url=url,
                headers=headers,
                content=body,
            )

        # notarise write operations after a successful upstream response
        method = request.method.upper()
        if _is_write(method, "/" + path) and upstream_resp.status_code < 400:
            operation = _operation_from(method, "/" + path)
            notary.record(
                operation,
                content=body.decode(errors="replace") if body else path,
                metadata={
                    "path": "/" + path,
                    "method": method,
                    "upstream_status": upstream_resp.status_code,
                },
            )

        return Response(
            content=upstream_resp.content,
            status_code=upstream_resp.status_code,
            headers=dict(upstream_resp.headers),
            media_type=upstream_resp.headers.get("content-type"),
        )

    @app.get("/_notary/status")
    async def status():
        return {
            "chain_length": notary.chain_length,
            "agent_id": notary.agent_id,
            "public_key": notary.public_key_pem,
        }

    return app


# default app (reads from env) — used by uvicorn
if _FASTAPI:
    app = None  # created lazily so import doesn't fail without env vars
    def _get_app():
        global app
        if app is None:
            app = make_app()
        return app
