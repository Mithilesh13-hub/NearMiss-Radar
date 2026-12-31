import csv
from collections import defaultdict, deque
from pathlib import Path

import numpy as np

W, H = 1280, 720  # Nexar frame size
Path("ttc").mkdir(exist_ok=True)

for path in Path("tracks").glob("*.csv"):
    history = defaultdict(deque)
    with open(path) as f, open(f"ttc/{path.name}", "w", newline="") as g:
        out = csv.writer(g)
        out.writerow(["time_s", "id", "class", "ttc_s", "in_path", "toward_path"])
        for r in csv.DictReader(f):
            t = float(r["time_s"])
            x1, y1, x2, y2 = (float(r[k]) for k in ("x1", "y1", "x2", "y2"))
            if y1 <= 2 or y2 >= H - 2:  # cut off, so height is unreliable
                continue
            x = (x1 + x2) / 2 / W
            q = history[r["id"]]
            q.append((t, np.log(y2 - y1), x))
            while t - q[0][0] > 0.5:
                q.popleft()
            if len(q) < 10:
                continue
            ts, heights, xs = map(np.array, zip(*q))
            growth = np.polyfit(ts, heights, 1)[0]
            if growth <= 1 / 3:  # keep only TTC under 3 s
                continue
            sideways = np.polyfit(ts, xs, 1)[0]
            toward = sideways if x < 0.5 else -sideways
            out.writerow([t, r["id"], r["class"], round(1 / growth, 2),
                          int(0.35 < x < 0.65), round(toward, 3)])