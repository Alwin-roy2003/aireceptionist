import json
from pathlib import Path

# Grab the NEWEST end-of-call-report file
files = sorted(
    Path("vapi_payloads").glob("*end-of-call-report*.json"),
    key=lambda p: p.stat().st_mtime,
)
f = files[-1]
print("Inspecting:", f.name)

data = json.load(open(f, encoding="utf-8"))
msg = data.get("message", {})

print("\n=== analysis (full) ===")
print(json.dumps(msg.get("analysis"), indent=2, ensure_ascii=False))

# Hunt for where the structured output landed anywhere in the payload
print("\n=== searching for 'patient_intake' / 'Armin' ===")
raw = json.dumps(data, ensure_ascii=False)
for key in ["patient_intake", "structuredData", "structuredOutputs", "Armin"]:
    print(f"{key}: {'FOUND' if key in raw else 'not found'}")

# Print artifact keys in case it's nested there
print("\n=== artifact KEYS ===")
print(list(msg.get("artifact", {}).keys()))