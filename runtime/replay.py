from .persistence import load_execution_events


def replay_execution(execution_id: str):
    events = load_execution_events(execution_id)
    # reconstruct lifecycle and steps
    lifecycle = []
    steps = []
    approvals = []
    for ev in events:
        t = ev.get('type')
        if t == 'lifecycle.transition' or t.startswith('execution.'):
            lifecycle.append(ev)
        if t == 'execution.step':
            steps.append(ev)
        if t == 'execution.approval':
            approvals.append(ev)
    return {
        'execution_id': execution_id,
        'lifecycle': lifecycle,
        'steps': steps,
        'approvals': approvals,
        'event_count': len(events),
    }


def validate_replay(original: dict, replayed: dict):
    # simple structural compare: counts and ordered types+step names
    report = {'valid': True, 'errors': []}
    if original['event_count'] != replayed['event_count']:
        report['valid'] = False
        report['errors'].append('event_count_mismatch')
    # compare ordered step names
    orig_steps = [s.get('step') for s in original['steps']]
    rep_steps = [s.get('step') for s in replayed['steps']]
    if orig_steps != rep_steps:
        report['valid'] = False
        report['errors'].append('steps_order_mismatch')
    # compare lifecycle states sequence
    orig_states = [e.get('state') for e in original['lifecycle']]
    rep_states = [e.get('state') for e in replayed['lifecycle']]
    if orig_states != rep_states:
        report['valid'] = False
        report['errors'].append('lifecycle_mismatch')
    return report
