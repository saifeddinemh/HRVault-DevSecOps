import json
import re
import subprocess
import time
from collections import defaultdict, deque
from datetime import datetime, timezone

events = defaultdict(deque)
last_alert = {}

def alert(kind, severity, actor, path):
    data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "alert": kind,
        "severity": severity,
        "actor": actor,
        "path": path
    }

    print(json.dumps(data), flush=True)

    with open("monitoring/alerts.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(data) + "\n")

process = subprocess.Popen(
    ["docker", "compose", "logs", "-f", "--tail=0", "--no-color", "web"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    encoding="utf-8",
    errors="replace"
)

print("[+] HRVault Security Monitor started", flush=True)

for line in process.stdout:
    match = re.search(r'\{.*\}', line)

    if not match:
        continue

    try:
        event = json.loads(match.group())
    except ValueError:
        continue

    kind = event.get("event")
    actor = event.get("actor")
    path = event.get("path", "")
    now = time.monotonic()

    key = (kind, actor)
    queue = events[key]
    queue.append(now)

    while queue and now - queue[0] > 60:
        queue.popleft()

    if kind == "login_failed" and len(queue) >= 5:
        if now - last_alert.get(key, -1000) >= 60:
            alert("POSSIBLE_BRUTE_FORCE", "HIGH", actor, path)
            last_alert[key] = now

    if kind == "access_denied":
        if path.startswith("/admin/"):
            alert("PRIVILEGE_ESCALATION_ATTEMPT", "HIGH", actor, path)

        elif re.fullmatch(r"/employees/\d+", path):
            alert("POSSIBLE_IDOR", "MEDIUM", actor, path)

        elif path.endswith("/approve"):
            alert("UNAUTHORIZED_APPROVAL", "HIGH", actor, path)

        if len(queue) >= 3:
            if now - last_alert.get(key, -1000) >= 60:
                alert("REPEATED_ACCESS_DENIED", "HIGH", actor, path)
                last_alert[key] = now
