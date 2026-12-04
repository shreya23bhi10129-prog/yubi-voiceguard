# Technical Defense — VoiceGuard

## Architecture and design

1. **What problem does VoiceGuard solve?**  
   It audits voice-agent transcripts for a defined set of unsafe patterns, redacts recognized PII, and returns explainable findings and invariant status.

2. **Why audit transcripts instead of raw audio?**  
   Transcript auditing isolates policy evaluation from speech recognition. An upstream ASR service can supply text. ASR accuracy and audio-specific risks remain outside this prototype's scope.

3. **Why FastAPI?**  
   It provides typed request validation, generated OpenAPI documentation, and a lightweight ASGI server with little boilerplate.

4. **Why deterministic rules?**  
   They are transparent, reproducible, low-latency, and easy to unit test. Their limitation is weaker semantic generalization than a well-evaluated contextual model.

5. **How would you add an LLM classifier safely?**  
   Use it as a secondary signal, require structured outputs, evaluate on a labeled dataset, calibrate thresholds, log model/prompt versions, and keep hard safety invariants deterministic.

6. **What is the data flow?**  
   Request validation → privacy redaction → policy evaluation → risk aggregation → invariant checks → structured response.

7. **What does the decision mean?**  
   `pass` means no configured rule fired; `review` means non-critical findings exist; `block` means at least one critical finding exists.

8. **How is risk calculated?**  
   The maximum severity weight is used, with a bounded additive privacy component. This simple aggregation is explainable but should be calibrated against labeled incidents.

9. **Why maximum severity rather than summing all findings?**  
   It prevents many low-severity findings from automatically outweighing one critical finding. A production model may use a calibrated weighted scheme.

10. **What are the current policy categories?**  
    Credential solicitation, unsupported definitive medical diagnosis, guaranteed financial-return claims, coercive disclosure, and recognized sensitive-data exposure.

## Privacy and invariants

11. **What does the privacy layer redact?**  
    Email addresses, phone-number-like strings, and Luhn-valid 13–19 digit card-like sequences.

12. **Why use Luhn validation?**  
    It filters many random numeric strings that are not valid payment-card-like sequences. It does not prove a number is an issued card.

13. **Does redaction guarantee no PII leakage?**  
    No. It covers selected patterns. Production needs broader detectors, contextual review, and tests against the organization's data types.

14. **Why return a safe transcript?**  
    It demonstrates a privacy-minimizing downstream representation and avoids echoing recognized sensitive values in the response.

15. **What is an invariant?**  
    A property that must hold for every accepted operation, such as critical findings always resulting in a block decision.

16. **Which invariants are implemented?**  
    Privacy-redaction status, audit completeness, and decision consistency.

17. **How would you make the privacy invariant stronger?**  
    Retain internal spans of every detected sensitive value and assert that none of those exact spans survives in the returned safe transcript.

18. **Why not store transcripts?**  
    This demo is stateless and avoids creating a sensitive data store. Production retention must be explicit, encrypted, access-controlled, and time-bounded.

## Concurrency and scale

19. **How does batch concurrency work?**  
    A bounded `ThreadPoolExecutor` processes independent transcript audits, with a maximum worker count supplied within validated limits.

20. **Why bound workers?**  
    Unbounded concurrency can exhaust memory and CPU. Limits provide backpressure at the request level.

21. **Does this prove 100,000 calls/day capacity?**  
    No. That is the assignment's scale context. Capacity must be benchmarked on representative hardware and realistic peak traffic.

22. **What average rate corresponds to 100,000 calls/day?**  
    Approximately 1.16 calls per second, but peak traffic can be much higher and transcript sizes vary.

23. **What is the likely bottleneck?**  
    For this small regex engine, request overhead and network/server concurrency may dominate. Larger transcripts, semantic models, or persistence would change the profile.

24. **How would you scale horizontally?**  
    Run stateless API replicas behind a load balancer, use a queue for asynchronous bulk ingestion, and export metrics to centralized observability.

25. **How would you prevent duplicate processing?**  
    Add idempotency keys and a durable store with unique constraints on tenant/call/event identifiers.

## Reliability, evaluation, and trade-offs

26. **What happens if one batch item is invalid?**  
    Pydantic validates the request schema before execution. A production batch API could support per-item validation outcomes to isolate malformed records.

27. **How are rules versioned?**  
    The response includes a policy version. Production should store immutable rule bundles and support controlled rollout and rollback.

28. **How do you measure false positives and false negatives?**  
    Evaluate against a representative, independently labeled dataset and report precision, recall, F1, confusion matrix, and per-category metrics.

29. **How do you test adversarial inputs?**  
    Add paraphrases, punctuation/spacing variations, unicode substitutions, long transcripts, malformed payloads, and benign near-matches to the test corpus.

30. **What is the biggest limitation?**  
    Regex rules cannot reliably infer intent or context. The current system is a transparent prototype, not a complete safety certification platform.

31. **How would you handle multiple languages?**  
    Add language detection and locale-specific policy packs, then validate each pack on a separately labeled multilingual test set.

32. **How would you handle policy updates?**  
    Use reviewed, version-controlled policy configurations, staged rollout, regression suites, and audit records containing the exact policy version.

33. **What security controls are missing for production?**  
    Authentication, authorization, TLS termination, rate limiting, tenant isolation, secret management, durable audit controls, and formal retention/deletion workflows.

34. **How would you improve monitoring?**  
    Export request counts, latency histograms, error rates, rule hit rates, invariant failures, and queue depth to a central monitoring system.

35. **What would you do next?**  
    Build a labeled benchmark corpus, improve semantic coverage, strengthen span-level redaction invariants, add authentication and durable storage, and load-test at expected peak rates.
