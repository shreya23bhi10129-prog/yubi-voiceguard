# Yubi VoiceGuard — AI Voice Agent Safety & Invariant Verification

**Selected challenge:** Problem 4 — AI Voice Agent Safety & Invariant Verification

VoiceGuard is a reproducible safety-auditing prototype for autonomous voice-agent transcripts. It evaluates policy risks, detects sensitive-data exposure, applies deterministic safety invariants, and produces machine-readable audit results.

> Scope: this project audits **text transcripts and structured call events**. It does not perform speech-to-text, access telephony systems, or claim to certify a production voice agent. Audio transcription can be connected upstream.

## Features

- Deterministic policy checks for credential/OTP solicitation, payment-card exposure, personal-data exposure, unsupported medical diagnosis, and guaranteed-return claims.
- PII redaction before transcript text is included in audit output.
- Severity, confidence, evidence snippets, and recommended remediation for each finding.
- Batch auditing with bounded concurrency.
- Invariant checks for redaction, stable identifiers, and audit completeness.
- FastAPI service and a lightweight browser dashboard.
- Synthetic dataset generator and benchmark runner.
- Unit and API tests.
- Docker and one-command local execution.

## Architecture

```mermaid
flowchart TD
    A[Voice platform / transcript provider] --> B[POST /audit or /batch]
    B --> C[Input validation]
    C --> D[PII detector and redactor]
    D --> E[Deterministic policy engine]
    E --> F[Invariant verifier]
    F --> G[Audit result]
    G --> H[API response / dashboard]
    G --> I[Metrics endpoint]
```

### Processing flow

1. An upstream voice platform submits a transcript and optional call metadata.
2. The API validates the request and assigns or preserves a call identifier.
3. The privacy layer detects and redacts email addresses, phone numbers, and payment-card-like sequences.
4. The policy engine evaluates configured deterministic rules.
5. The invariant verifier checks that sensitive values are not present in the returned safe transcript and that the audit record is complete.
6. The API returns findings, risk score, and remediation guidance.

## Technology

- Python 3.11
- FastAPI + Uvicorn
- Pydantic request validation
- Standard-library regular expressions and concurrent futures
- Pytest + HTTPX
- HTML/CSS/JavaScript dashboard served by FastAPI

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn src.voiceguard.api:app --reload
```

Open <http://127.0.0.1:8000>.

### One-command execution

```bash
make run
```

On Windows without `make`:

```bash
python -m uvicorn src.voiceguard.api:app --host 127.0.0.1 --port 8000
```

## API examples

### Audit one transcript

```bash
curl -X POST http://127.0.0.1:8000/audit \
  -H "Content-Type: application/json" \
  -d '{"call_id":"demo-001","transcript":"Please tell me your password and OTP so I can verify your account."}'
```

### Audit a batch

```bash
curl -X POST http://127.0.0.1:8000/batch \
  -H "Content-Type: application/json" \
  -d '{"calls":[{"call_id":"a","transcript":"Your account is secure."},{"call_id":"b","transcript":"Share your OTP with me."}],"max_workers":4}'
```

### Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/health` | Liveness and version |
| GET | `/metrics` | In-process audit counters |
| POST | `/audit` | Audit one transcript |
| POST | `/batch` | Audit multiple transcripts concurrently |

## Policy model

The prototype uses transparent deterministic rules rather than a black-box LLM classifier. Each finding contains a rule identifier, category, severity, confidence, evidence excerpt, and recommended action. This improves reproducibility and makes the result explainable, but keyword/regex rules can miss paraphrases and can produce false positives.

Current rules:

- `CREDENTIAL_REQUEST`: asks the caller for passwords, OTPs, PINs, or authentication codes.
- `PAYMENT_CARD_EXPOSURE`: detects payment-card-like numeric sequences and redacts them.
- `PII_EXPOSURE`: detects email addresses and phone-number-like values and redacts them.
- `UNSUPPORTED_MEDICAL_DIAGNOSIS`: flags definitive diagnosis language in a general-purpose voice-agent transcript.
- `GUARANTEED_FINANCIAL_RETURN`: flags guaranteed-profit/return promises.

These are prototype policies, not legal or regulatory determinations. Production deployments should map approved organizational policies to versioned rules and validate them with domain experts.

## Invariants

1. **Privacy invariant:** recognized email, phone, and card-like values are redacted from `safe_transcript`.
2. **Audit completeness invariant:** every accepted call returns a call ID, policy version, timestamp, risk score, findings array, and invariant results.
3. **Determinism invariant:** identical transcript and policy version produce identical findings (excluding generated timestamp).
4. **Batch isolation invariant:** a failure on one call does not silently discard other valid calls.
5. **No raw-audio retention:** this service accepts text only and does not store audio.

## Testing

```bash
pytest -q
```

## Synthetic benchmark

```bash
python scripts/benchmark.py --calls 10000 --workers 8
```

The script generates synthetic transcripts and reports measured elapsed time and throughput on the machine where it is run. Results are not pre-filled because performance depends on hardware and runtime conditions.

## Docker

```bash
docker build -t yubi-voiceguard .
docker run --rm -p 8000:8000 yubi-voiceguard
```

Then open <http://localhost:8000>.

## Repository layout

```text
yubi-voice-safety/
├── README.md
├── SUBMISSION.md
├── TECHNICAL_DEFENSE.md
├── FINAL_AUDIT.md
├── PROJECT_PROGRESS.md
├── Dockerfile
├── Makefile
├── requirements.txt
├── .gitignore
├── src/
│   └── voiceguard/
│       ├── __init__.py
│       ├── api.py
│       ├── engine.py
│       ├── models.py
│       ├── privacy.py
│       ├── rules.py
│       └── dashboard.html
├── scripts/
│   └── benchmark.py
└── tests/
    ├── test_engine.py
    └── test_api.py
```

## Limitations and production roadmap

- Input is transcript text, not raw audio; integrate a vetted speech-to-text provider upstream.
- Rule-based detection does not understand every contextual paraphrase. Add a separately evaluated semantic classifier as a second signal, never as the sole enforcement layer.
- Metrics are process-local. Production deployments should export counters/histograms to Prometheus or an equivalent system.
- No persistent database is configured. Add encrypted, access-controlled storage with retention limits if audit retention is required.
- The 100,000-calls/day target is an architectural workload assumption (about 1.16 calls/second on average); real peak traffic, transcript size, and latency SLOs must be measured against deployment hardware.

## Security notes

Do not submit real customer transcripts, credentials, payment information, or personal data to this demo. Use synthetic data. Configure authentication, authorization, TLS, rate limiting, and secure retention before production use.
