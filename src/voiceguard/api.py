from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from . import __version__
from .models import AuditRequest, BatchRequest
from .engine import audit_call

app = FastAPI(
    title="Yubi VoiceGuard",
    description="Deterministic safety auditing and invariant verification for voice-agent transcripts.",
    version=__version__,
)

_counter_lock = Lock()
_metrics = {"audits_total": 0, "findings_total": 0, "blocked_total": 0}


def _record(result):
    with _counter_lock:
        _metrics["audits_total"] += 1
        _metrics["findings_total"] += len(result.findings)
        _metrics["blocked_total"] += int(result.decision == "block")


@app.get("/", response_class=HTMLResponse)
def dashboard():
    with open(__file__.replace("api.py", "dashboard.html"), encoding="utf-8") as handle:
        return handle.read()


@app.get("/health")
def health():
    return {"status": "ok", "service": "voiceguard", "version": __version__}


@app.get("/metrics")
def metrics():
    with _counter_lock:
        return dict(_metrics)


@app.post("/audit")
def audit(request: AuditRequest):
    result = audit_call(request)
    _record(result)
    return result


@app.post("/batch")
def batch_audit(request: BatchRequest):
    try:
        with ThreadPoolExecutor(max_workers=request.max_workers) as executor:
            results = list(executor.map(audit_call, request.calls))
        for result in results:
            _record(result)
        return {
            "processed": len(results),
            "blocked": sum(item.decision == "block" for item in results),
            "review": sum(item.decision == "review" for item in results),
            "passed": sum(item.decision == "pass" for item in results),
            "invariant_failures": sum(not item.invariant_passed for item in results),
            "results": results,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Batch audit failed: {type(exc).__name__}") from exc
