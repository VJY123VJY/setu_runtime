import json
import os
import threading
from datetime import datetime

BASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
LEDGER_FILE = os.path.join(BASE_DIR, 'ledger.jsonl')
LOCK = threading.Lock()


def init_storage():
    os.makedirs(BASE_DIR, exist_ok=True)
    if not os.path.exists(LEDGER_FILE):
        open(LEDGER_FILE, 'w').close()


def _now_iso():
    return datetime.utcnow().isoformat() + 'Z'


def append_event(execution_id: str, event: dict):
    """Append an event to the ledger. Event will be enriched with timestamp and execution_id."""
    init_storage()
    record = {
        'execution_id': execution_id,
        'timestamp': _now_iso(),
        **event
    }
    with LOCK:
        with open(LEDGER_FILE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')
    return record


def load_execution_events(execution_id: str):
    init_storage()
    res = []
    if not os.path.exists(LEDGER_FILE):
        return res
    with open(LEDGER_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            if obj.get('execution_id') == execution_id:
                res.append(obj)
    return res


def list_executions():
    init_storage()
    ids = []
    if not os.path.exists(LEDGER_FILE):
        return ids
    with open(LEDGER_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            eid = obj.get('execution_id')
            if eid and eid not in ids:
                ids.append(eid)
    return ids
