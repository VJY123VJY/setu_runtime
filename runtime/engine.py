import uuid
from datetime import datetime
from typing import Any, Dict, List
from .persistence import append_event


class LifecycleError(Exception):
    pass


ALLOWED_TRANSITIONS = {
    'PENDING': ['RUNNING', 'CANCELLED'],
    'RUNNING': ['PAUSED', 'COMPLETED', 'FAILED', 'CANCELLED'],
    'PAUSED': ['RUNNING', 'CANCELLED', 'FAILED'],
}
TERMINAL_STATES = {'COMPLETED', 'FAILED', 'CANCELLED'}


class RuntimeEngine:
    def __init__(self, worker: str = 'worker-1', agent: str = 'agent-1'):
        self.worker = worker
        self.agent = agent

    def _now(self):
        return datetime.utcnow().isoformat() + 'Z'

    def create_execution(self, metadata: Dict[str, Any] = None) -> str:
        eid = str(uuid.uuid4())
        event = {
            'type': 'execution.created',
            'state': 'PENDING',
            'metadata': metadata or {},
            'worker': self.worker,
            'agent': self.agent,
        }
        append_event(eid, event)
        return eid

    def transition(self, execution_id: str, from_state: str, to_state: str, reason: str = None):
        # validate transition
        if from_state == to_state:
            # idempotent
            return append_event(execution_id, {'type': 'lifecycle.transition', 'state': to_state, 'from': from_state, 'worker': self.worker, 'agent': self.agent, 'reason': reason})
        allowed = ALLOWED_TRANSITIONS.get(from_state, [])
        if to_state not in allowed:
            raise LifecycleError(f'Invalid transition {from_state} -> {to_state}')
        return append_event(execution_id, {'type': 'lifecycle.transition', 'state': to_state, 'from': from_state, 'worker': self.worker, 'agent': self.agent, 'reason': reason})

    def start(self, execution_id: str):
        # move PENDING -> RUNNING
        self.transition(execution_id, 'PENDING', 'RUNNING')

    def pause(self, execution_id: str):
        self.transition(execution_id, 'RUNNING', 'PAUSED')

    def resume(self, execution_id: str):
        self.transition(execution_id, 'PAUSED', 'RUNNING')

    def complete(self, execution_id: str, result: Any = None):
        append_event(execution_id, {'type': 'execution.completed', 'state': 'COMPLETED', 'worker': self.worker, 'agent': self.agent, 'result': result})

    def fail(self, execution_id: str, reason: str, retryable: bool = False):
        append_event(execution_id, {'type': 'execution.failed', 'state': 'FAILED', 'worker': self.worker, 'agent': self.agent, 'reason': reason, 'retryable': retryable})

    def cancel(self, execution_id: str, reason: str = None):
        append_event(execution_id, {'type': 'execution.cancelled', 'state': 'CANCELLED', 'worker': self.worker, 'agent': self.agent, 'reason': reason})

    def record_step(self, execution_id: str, step_name: str, step_input: Any, step_result: Any = None, failure: str = None, retry: Dict = None):
        event = {
            'type': 'execution.step',
            'state': 'RUNNING',
            'step': step_name,
            'input': step_input,
            'result': step_result,
            'failure': failure,
            'retry': retry or {},
            'worker': self.worker,
            'agent': self.agent,
        }
        return append_event(execution_id, event)

    def record_approval(self, execution_id: str, approver: str, decision: str, note: str = None):
        event = {
            'type': 'execution.approval',
            'state': 'PAUSED' if decision == 'PENDING' else 'RUNNING',
            'approver': approver,
            'decision': decision,
            'note': note,
            'worker': self.worker,
            'agent': self.agent,
        }
        return append_event(execution_id, event)
