import csv, json
from collections import defaultdict
from pathlib import Path

import cv2

Path("events").mkdir(exist_ok=True)
events = []

for path in Path("ttc").glob("*.csv"):
    by_id = defaultdict(list)
    with open(path) as f:
        for r in csv.DictReader(f):
            for k in ("time_s", "ttc_s", "toward_path"):
                r[k] = float(r[k])
            r["in_path"] = r["in_path"] == "1"
            if r["in_path"] or r["toward_path"] > 0.1:
                by_id[r["id"]].append(r)

    cap = cv2.VideoCapture(f"data/dev/{path.stem}.mp4")
    for i, rows in by_id.items():
        groups = [[rows[0]]]
        for r in rows[1:]:
            if r["time_s"] - groups[-1][-1]["time_s"] <= 1:
                groups[-1].append(r)
            else:
                groups.append([r])

        for g in groups:
            if len(g) < 3:  # ignore flickers
                continue
            peak = min(g, key=lambda r: r["ttc_s"])
            moving_in = max(r["toward_path"] for r in g) > 0.1
            if moving_in:
                kind = "crossing" if peak["class"] == "person" else "cut-in"
            else:
                kind = "closing ahead"
            weight = 1 if any(r["in_path"] for r in g) else 0.7
            thumb = f"events/{path.stem}_{i}_{int(peak['time_s'] * 1000)}.jpg"
            cap.set(cv2.CAP_PROP_POS_MSEC, peak["time_s"] * 1000)
            ok, image = cap.read()
            if ok:
                cv2.imwrite(thumb, image)
            events.append({
                "video": f"{path.stem}.mp4", "type": kind, "object": peak["class"],
                "start_s": g[0]["time_s"], "end_s": g[-1]["time_s"],
                "peak_s": peak["time_s"], "min_ttc_s": peak["ttc_s"],
                "risk": round((3 - peak["ttc_s"]) / 3 * 100 * weight),
                "thumbnail": thumb,
            })
    cap.release()

events.sort(key=lambda e: e["risk"], reverse=True)
Path("events.json").write_text(json.dumps(events, indent=2))
for e in events:
    print(e["video"], e["peak_s"], e["type"], e["object"], e["risk"])