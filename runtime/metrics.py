from .persistence import list_executions, load_execution_events
from statistics import mean


def compute_metrics():
    exec_ids = list_executions()
    metrics = {
        'execution_count': len(exec_ids),
        'active_workers': set(),
        'idle_workers': set(),
        'completed_executions': 0,
        'failed_executions': 0,
        'retries': 0,
        'approval_requests': 0,
        'replay_operations': 0,
        'average_execution_duration_seconds': None,
    }
    durations = []
    for eid in exec_ids:
        events = load_execution_events(eid)
        # workers seen
        for e in events:
            w = e.get('worker')
            if w:
                metrics['active_workers'].add(w)
            if e.get('type') == 'execution.failed' and e.get('state') == 'FAILED':
                metrics['failed_executions'] += 1
            if e.get('type') == 'execution.completed' and e.get('state') == 'COMPLETED':
                metrics['completed_executions'] += 1
            if e.get('type') == 'execution.step' and e.get('retry'):
                if e.get('retry').get('attempts', 0) > 0:
                    metrics['retries'] += 1
            if e.get('type') == 'execution.approval':
                metrics['approval_requests'] += 1
        # duration from first to last event
        if events:
            from datetime import datetime
            t0 = datetime.fromisoformat(events[0]['timestamp'].replace('Z',''))
            t1 = datetime.fromisoformat(events[-1]['timestamp'].replace('Z',''))
            durations.append((t1 - t0).total_seconds())
    metrics['active_workers'] = len(metrics['active_workers'])
    metrics['idle_workers'] = 0
    metrics['replay_operations'] = 0
    if durations:
        metrics['average_execution_duration_seconds'] = mean(durations)
    return metrics
