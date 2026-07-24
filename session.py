import json
import os
from datetime import datetime

SESSION_DIR = os.path.expanduser("~/.harness/sessions")


def save_session(messages, session_id=None):
    os.makedirs(SESSION_DIR, exist_ok=True)
    session_id = session_id or datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(SESSION_DIR, f"{session_id}.json")
    safe = []
    for m in messages:
        if isinstance(m, dict):
            safe.append(m)
    with open(path, "w") as f:
        json.dump(safe, f, indent=2, ensure_ascii=False)
    return session_id


def load_session(session_id):
    path = os.path.join(SESSION_DIR, f"{session_id}.json")
    with open(path) as f:
        return json.load(f)


def list_sessions():
    os.makedirs(SESSION_DIR, exist_ok=True)
    sessions = []
    for name in sorted(os.listdir(SESSION_DIR), reverse=True):
        if name.endswith(".json"):
            sessions.append(name.replace(".json", ""))
    return sessions
