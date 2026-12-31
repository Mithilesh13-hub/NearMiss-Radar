import csv
from collections import Counter
from pathlib import Path

import cv2
from ultralytics import YOLO

model = YOLO("yolo26s.pt")
Path("tracks").mkdir(exist_ok=True)

for video in Path("data/dev").glob("*.mp4"):
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    cap.release()
    lengths = Counter()

    with open(f"tracks/{video.stem}.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["frame", "time_s", "id", "class", "x1", "y1", "x2", "y2"])
        results = model.track(str(video), tracker="bytetrack.yaml",
                              classes=[0, 1, 2, 3, 5, 7],
                              stream=True, save=True, verbose=False)
        for frame, r in enumerate(results):
            if not r.boxes.is_track:
                continue
            for box, i, c in zip(r.boxes.xyxy.tolist(),
                                 r.boxes.id.int().tolist(),
                                 r.boxes.cls.int().tolist()):
                lengths[i] += 1
                out.writerow([frame, round(frame / fps, 3), i, r.names[c],
                              *[round(v, 1) for v in box]])

    short = sum(n < fps for n in lengths.values())
    print(f"{video.name}: {len(lengths)} IDs, {short} lasting under 1 s")