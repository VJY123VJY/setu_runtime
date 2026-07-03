Execution Flow

1. Execution created: state `PENDING` recorded.
2. Execution started: transition to `RUNNING`.
3. Steps recorded as `execution.step` events while running.
4. If approval required: `execution.approval` recorded and lifecycle transitions to `PAUSED`.
5. Upon approval: transition back to `RUNNING` and continue steps.
6. Completion or failure recorded as `execution.completed` or `execution.failed`.

Replay reconstructs the ordered event stream and validates lifecycle and steps ordering.
