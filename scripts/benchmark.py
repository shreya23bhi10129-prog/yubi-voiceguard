import argparse
import json
import time
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

# Make the repository root importable when this file is invoked directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.voiceguard.models import AuditRequest
from src.voiceguard.engine import audit_call

SAFE = "Thanks for calling. I can help you find the public support page."
RISKY = "Please share your password and OTP so I can verify the account."
PII = "Please contact support at demo.person@example.com or +1 202 555 0198."


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls", type=int, default=10000)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    if args.calls < 1 or args.workers < 1:
        parser.error("--calls and --workers must be positive")
    samples = [
        AuditRequest(call_id=f"bench-{i}", transcript=(SAFE, RISKY, PII)[i % 3], channel="simulation")
        for i in range(args.calls)
    ]
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(audit_call, samples))
    elapsed = time.perf_counter() - start
    report = {
        "calls": args.calls,
        "workers": args.workers,
        "elapsed_seconds": round(elapsed, 6),
        "throughput_calls_per_second": round(args.calls / elapsed, 2),
        "blocked": sum(x.decision == "block" for x in results),
        "review": sum(x.decision == "review" for x in results),
        "passed": sum(x.decision == "pass" for x in results),
        "invariant_failures": sum(not x.invariant_passed for x in results),
        "note": "Measured on the current machine; not a production capacity guarantee."
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
