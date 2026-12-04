# Final Audit Checklist

This file is a checklist to complete after running the project in the submission environment.

| Requirement | Implementation | Verification |
|---|---|---|
| Problem 4 transcript auditing | Implemented | Run `pytest -q` |
| Privacy redaction | Email, phone, Luhn-valid card-like values | Review privacy tests |
| Policy findings | Deterministic versioned rules | Review engine tests |
| Invariant results | Three invariant checks | Inspect API output |
| Concurrent batch API | Bounded thread pool | Run batch API test |
| Browser dashboard | Served by FastAPI | Run dashboard test |
| Dependency pinning | requirements.txt pinned | Clean install |
| Docker | Dockerfile included | Build and run image |
| One-command routine | Makefile `make run` | Execute on target OS |
| 800-word submission report | Draft included | Recount after personal edits |
| Benchmarks | Script included | Run on submission machine |
| Technical defense | 35 questions included | Candidate review |

## Honest verification status

The repository generator creates the source files and test suite. Tests, Docker build, live UI behavior, and performance benchmarks must be executed in the target environment before these items can be marked verified. Do not represent unexecuted checks as passing.
