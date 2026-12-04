.PHONY: run test benchmark
run:
	python -m uvicorn src.voiceguard.api:app --host 127.0.0.1 --port 8000
test:
	pytest -q
benchmark:
	python scripts/benchmark.py --calls 10000 --workers 8
