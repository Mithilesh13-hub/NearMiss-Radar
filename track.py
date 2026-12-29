from ultralytics import YOLO

model = YOLO("yolo26n.pt")

for r in model.track("clip.mp4", tracker="bytetrack.yaml",
                     classes=[0, 1, 2, 3, 5, 7],
                     stream=True, save=True):
    if r.boxes.is_track:
        print(r.boxes.id.int().tolist())