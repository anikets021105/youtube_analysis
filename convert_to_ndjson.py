import json

# Load the array JSON
data = json.load(open("ecommerce_events.json"))

# Write as NDJSON
with open("events_ndjson.json", "w") as f:
    for item in data:
        f.write(json.dumps(item) + "\n")