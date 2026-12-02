from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from app import config
from app.audit import AuditError, run_audit
from app.security import InvalidURL

app = FastAPI(title="SEO Audit Assistant", version="1.0")
STATIC = Path(__file__).parent / "static"


class AuditRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")        # typo like {"ulr": ...} -> clear error
    url: str = Field(description="Website to audit, e.g. https://example.com")
    max_pages: int = Field(config.DEFAULT_MAX_PAGES, ge=1, le=config.HARD_MAX_PAGES)
    use_llm: bool = True


def error(status: int, code: str, message: str, details=None) -> JSONResponse:
    body = {"error": {"code": code, "message": message}}
    if details:
        body["error"]["details"] = details
    return JSONResponse(status_code=status, content=body)


@app.exception_handler(RequestValidationError)
async def validation_handler(_req: Request, exc: RequestValidationError):
    details = [{"field": ".".join(str(p) for p in e["loc"][1:]) or "body", "message": e["msg"]}
               for e in exc.errors()]
    return error(422, "invalid_request", "Request body is invalid", details)


@app.exception_handler(InvalidURL)
async def invalid_url_handler(_req: Request, exc: InvalidURL):
    return error(400, "invalid_url", str(exc))


@app.exception_handler(AuditError)
async def audit_error_handler(_req: Request, exc: AuditError):
    return error(502, "fetch_failed", str(exc))


@app.post("/audit")
def audit(req: AuditRequest):
    # Plain `def` on purpose: FastAPI runs it in a worker thread, so the blocking crawl
    # does not freeze the server for other requests.
    return run_audit(req.url, req.max_pages, req.use_llm)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")
