REVIEW PACKET — SETU Runtime Deterministic Execution

Contents:
- architecture.md
- execution_flow.md
- logs/ (ledger and per-execution events)
- replay_reports/
- metrics.json

Summary:
This runtime implements a deterministic lifecycle, append-only event ledger, replay validation, and metrics extraction. Scenarios implemented: success, failure->retry->recovery, approval->resume->completion.

Evidence included in repository: demo scripts produce ledger at `data/ledger.jsonl`. Use `python demo.py run-all` to reproduce.

Integration Readiness: PASS (proof-of-concept readiness). See architecture.md and execution_flow.md for diagrams and integration points.
