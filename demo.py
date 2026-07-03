import sys
import time
from runtime import RuntimeEngine
from runtime.persistence import load_execution_events, list_executions
from runtime.replay import replay_execution, validate_replay
from runtime.metrics import compute_metrics


def scenario_success(engine: RuntimeEngine):
    eid = engine.create_execution({'scenario': 'success'})
    engine.start(eid)
    engine.record_step(eid, 'step-1', {'x': 1}, step_result={'y': 2})
    engine.record_step(eid, 'step-2', {'y': 2}, step_result={'z': 3})
    engine.complete(eid, result={'out': 3})
    return eid


def scenario_failure_retry(engine: RuntimeEngine):
    eid = engine.create_execution({'scenario': 'failure-retry'})
    engine.start(eid)
    # first attempt fails
    engine.record_step(eid, 'step-1', {'x': 10}, failure='timeout', retry={'attempts': 1})
    engine.record_step(eid, 'step-1', {'x': 10}, step_result={'y': 20}, retry={'attempts': 2})
    engine.record_step(eid, 'step-2', {'y': 20}, step_result={'z': 30})
    engine.complete(eid, result={'out': 30})
    return eid


def scenario_approval(engine: RuntimeEngine):
    eid = engine.create_execution({'scenario': 'approval'})
    engine.start(eid)
    engine.record_step(eid, 'step-1', {'x': 5}, step_result={'y': 6})
    # approval required
    engine.record_approval(eid, approver='admin', decision='PENDING', note='need approval')
    # pause lifecycle
    engine.transition(eid, 'RUNNING', 'PAUSED', reason='awaiting_approval')
    # approval granted
    engine.record_approval(eid, approver='admin', decision='APPROVED', note='ok')
    engine.transition(eid, 'PAUSED', 'RUNNING', reason='resumed_after_approval')
    engine.record_step(eid, 'step-2', {'y': 6}, step_result={'z': 7})
    engine.complete(eid, result={'out': 7})
    return eid


def run_all():
    engine = RuntimeEngine(worker='demo-worker', agent='demo-agent')
    print('Running scenarios...')
    e1 = scenario_success(engine)
    time.sleep(0.1)
    e2 = scenario_failure_retry(engine)
    time.sleep(0.1)
    e3 = scenario_approval(engine)
    print('Scenarios completed:', e1, e2, e3)
    return [e1, e2, e3]


def replay_and_validate(eid):
    orig = replay_execution(eid)
    # re-read events as original; for this simple demo replay returns same structure
    rep = replay_execution(eid)
    report = validate_replay(orig, rep)
    print(f'Replay report for {eid}:', report)
    return report


def show_metrics():
    m = compute_metrics()
    print('Metrics:')
    for k, v in m.items():
        print(f'  {k}: {v}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python demo.py [run-all|replay <id>|metrics|list]')
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == 'run-all':
        ids = run_all()
        print('Generated executions:', ids)
    elif cmd == 'replay':
        if len(sys.argv) < 3:
            print('Provide execution id')
            sys.exit(1)
        replay_and_validate(sys.argv[2])
    elif cmd == 'metrics':
        show_metrics()
    elif cmd == 'list':
        print(list_executions())
    else:
        print('Unknown command')
