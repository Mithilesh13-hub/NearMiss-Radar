import json, re
from pathlib import Path

from flask import Flask, jsonify, request, send_file, send_from_directory

ROOT = Path(__file__).parent
app = Flask(__name__)

OBJECTS = {"bicycle": "cyclist|bicycle|bike", "motorcycle": "motorcycle|motorbike",
           "car": "car", "bus": "bus(es)?", "truck": "truck|lorry",
           "person": "pedestrian|person|people"}
TYPES = {"cut-in": "cut(s|ting)?[- ]?in", "crossing": "cross(es|ing)?",
         "closing ahead": "ahead|closing|braking|tailgating"}

def match(q, table):
    return {k for k, p in table.items() if re.search(rf"\b({p})s?\b", q)}

@app.get("/")
def home():
    return send_file(ROOT / "viewer.html")

@app.get("/api/events")
def search():
    q = request.args.get("q", "").lower().strip()
    events = json.loads((ROOT / "events.json").read_text())
    if q:
        objects, types = match(q, OBJECTS), match(q, TYPES)
        events = [e for e in events if (objects or types)
                  and (not objects or e["object"] in objects)
                  and (not types or e["type"] in types)]
    return jsonify(sorted(events, key=lambda e: (e["video"], e["start_s"])))

@app.get("/video/<name>")
def video(name):
    return send_from_directory(ROOT / "data" / "dev", name)

@app.get("/events/<name>")
def thumbnail(name):
    return send_from_directory(ROOT / "events", name)

app.run()