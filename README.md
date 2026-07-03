SETU Runtime — Deterministic Execution Proof

This project is a self-contained deterministic runtime prototype designed to demonstrate:
- deterministic execution lifecycle
- append-only event ledger persistence
- replay validation reproducing execution
- runtime metrics and scenario evidence

See REVIEW_PACKET.md for the integration readiness report and execution evidence.

Usage:
- Create a Python 3.10+ virtualenv and install dependencies (none required).
- Run scenarios: `python demo.py run-all`
- Run replay validation: `python demo.py replay <execution_id>`
- Collect metrics: `python demo.py metrics`
