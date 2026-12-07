
"""YOLOv5 pretrained object-appearance monitor with authenticated Django uploads."""

import argparse
import os
from pathlib import Path
import sys

import cv2
from dotenv import load_dotenv

from event_detection import ChangeDetector
from uploader import EventUploader


HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")
ANIMAL_CLASSES = {"cat", "dog", "bird"}


def get_model(repo, weights):
    import torch

    if not repo.is_dir():
        raise FileNotFoundError(f"Missing YOLOv5 repository at {repo}.")
    if not weights.is_file():
        raise FileNotFoundError(f"Missing pretrained YOLOv5 weights at {weights}.")

    model = torch.hub.load(str(repo), "custom", path=str(weights), source="local")
    model.conf = float(os.getenv("YOLO_CONF", "0.45"))
    return model


def run(source, display=True):
    repo = Path(os.getenv("YOLOV5_REPO", "yolov5"))
    weights = Path(os.getenv("YOLOV5_WEIGHTS", "yolov5s.pt"))

    if not repo.is_absolute():
        repo = HERE / repo
    if not weights.is_absolute():
        weights = HERE / weights

    model = get_model(repo, weights)
    animal_conf = float(os.getenv("ANIMAL_CONF", "0.60"))

    raw_monitored = os.getenv("MONITORED_CLASSES", "person").strip()
    monitored = (
        None
        if raw_monitored.lower() == "all"
        else [name.strip() for name in raw_monitored.split(",") if name.strip()]
    )

    detector = ChangeDetector(monitored)
    uploader = EventUploader(
        os.getenv("DJANGO_BASE_URL", "http://127.0.0.1:8000"),
        os.getenv("DJANGO_API_TOKEN", ""),
        os.getenv("STUDENT_SUFFIX", ""),
    )

    camera_source = int(source) if str(source).isdigit() else str(source)
    capture = cv2.VideoCapture(camera_source)
    if not capture.isOpened():
        raise RuntimeError("Camera or video could not open. Check source / permissions / file path.")

    print("Monitoring started. Use ESC to stop.")
    print("Monitored classes:", ", ".join(monitored) if monitored is not None else "all")
    print("Animal confidence threshold:", animal_conf)
    print("Student suffix configured:", bool(os.getenv("STUDENT_SUFFIX")))

    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = model(rgb)
            classes = []
            rendered = frame.copy()

            for x1, y1, x2, y2, confidence, cls_idx in results.xyxy[0].detach().cpu().tolist():
                cls_id = int(cls_idx)
                name = model.names[cls_id]

                if name in ANIMAL_CLASSES and float(confidence) < animal_conf:
                    continue

                classes.append(name)
                cv2.rectangle(
                    rendered,
                    (int(x1), int(y1)),
                    (int(x2), int(y2)),
                    (0, 220, 70),
                    2,
                )
                cv2.putText(
                    rendered,
                    f"{name} {confidence:.2f}",
                    (int(x1), max(int(y1) - 7, 16)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 220, 70),
                    2,
                )

            new_classes = detector.update(classes)
            if new_classes:
                try:
                    record = uploader.send(new_classes, rendered)
                    print(
                        "UPLOAD OK: status=201, post id=",
                        record.get("id"),
                        "classes=",
                        new_classes,
                    )
                except Exception as exc:
                    print(
                        "UPLOAD FAILED:",
                        type(exc).__name__,
                        str(exc)[:200],
                        file=sys.stderr,
                    )

            if display:
                cv2.imshow("YOLOv5 Object Appearance Monitor", rendered)
                if (cv2.waitKey(1) & 0xFF) == 27:
                    break
    finally:
        capture.release()
        if display:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="0", help="Webcam index (0) or your own video path")
    parser.add_argument("--no-display", action="store_true", help="Run without cv2 window")
    args = parser.parse_args()
    run(args.source, display=not args.no_display)
