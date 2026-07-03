Runtime Architecture

- Runtime Engine: `runtime/engine.py` — manages lifecycle and records events.
- Persistence: `runtime/persistence.py` — append-only JSONL ledger at `data/ledger.jsonl`.
- Replay: `runtime/replay.py` — reconstructs lifecycle, steps, and approvals from ledger.
- Metrics: `runtime/metrics.py` — computes runtime metrics from ledger.

Integration Points:
- Ledger file: downstream systems can ingest `data/ledger.jsonl`.
- Replay API: `replay_execution(eid)` returns structured execution reconstruction.
- Metrics: `compute_metrics()` returns runtime metrics suitable for Prometheus export.
