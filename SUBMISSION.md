# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** [FULL NAME]  
**Institution & Roll Identifier:** [COLLEGE | ROLL NUMBER]  
**GitHub Repository Link:** [REPOSITORY URL]  
**Target Commit Hash:** [COMMIT SHA]

## 1. Problem Definition
Autonomous voice agents can produce unsafe or non-compliant responses at scale. This project provides a transcript-level auditing service that detects selected high-risk policy patterns, redacts recognized sensitive data, and verifies non-negotiable audit invariants.

## 2. Solution Approach with use case
A voice platform submits a transcript to the audit API. The service validates the request, redacts recognized personal data, evaluates versioned deterministic policy rules, calculates a risk score, and returns a pass/review/block decision with remediation guidance. Batch processing supports concurrent evaluation of many calls.

## 3. User Interface Design
A browser dashboard provides a transcript input area, live audit action, operational counters, and structured audit output. The dashboard calls the same API used by external clients.

## 4. System Architecture & Technical Approach
The system uses FastAPI, Pydantic validation, a privacy-redaction layer, a deterministic regular-expression policy engine, an invariant verifier, and bounded thread-pool batch processing. Deterministic rules make outcomes reproducible and explainable. Policy version `voiceguard-policy-1.0.0` identifies the active rule set.

## 5. Invariants, Concurrency & Edge Conditions
The service checks privacy-redaction, audit completeness, and decision consistency. Batch processing has a bounded worker count and processes independent calls. Request size and batch size are constrained. The service accepts transcripts only and does not retain raw audio.

## 6. Empirical Benchmarks & Performance Metrics
Run `python scripts/benchmark.py --calls 10000 --workers 8` to measure throughput on the target machine. Record the actual output, CPU, memory, Python version, and environment here before submission. No benchmark value is asserted until measured on the submission environment.

## 7. Trade-Off Analysis & Scalability Limits
Deterministic rules are fast, transparent, and testable, but can miss contextual paraphrases and may produce false positives. The initial service uses process-local metrics and in-memory execution. At higher peak traffic, deploy multiple stateless API workers, external metrics, queue-based ingestion, and durable encrypted audit storage. Validate capacity using representative peak workloads rather than average daily volume alone.

## 8. AI Assistance Audit Log
Development assistance: [LIST THE ACTUAL AI TOOLS USED]. Record a genuine example of generated logic that was incorrect, how it was detected through review or testing, and the correction made. Do not claim an issue that did not occur.
