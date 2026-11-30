import json
from collections import Counter

with open("monitoring/alerts.jsonl", encoding="utf-8") as f:
    alerts = [json.loads(line) for line in f if line.strip()]

print("===== HRVault Security Metrics =====")
print("Total alerts:", len(alerts))

print("\nBy severity:")
for key, value in Counter(a["severity"] for a in alerts).items():
    print(key, ":", value)

print("\nBy attack type:")
for key, value in Counter(a["alert"] for a in alerts).items():
    print(key, ":", value)
