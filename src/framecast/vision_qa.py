"""Vision QA: subject/face detection for smart caption placement & reference consistency."""

from __future__ import annotations

from pathlib import Path
from typing import Literal, Optional, Tuple

import cv2
import numpy as np

from framecast.models import SubjectBox


def _load_face_cascade() -> Optional[cv2.CascadeClassifier]:
    cascade_path = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
    if cascade_path.is_file():
        clf = cv2.CascadeClassifier(str(cascade_path))
        if not clf.empty():
            return clf
    return None


def detect_subject_box(image_bgr: np.ndarray) -> SubjectBox:
    """Detect primary face or salient foreground object in normalized [0..1] coords."""
    h, w = image_bgr.shape[:2]
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)

    cascade = _load_face_cascade()
    if cascade is not None:
        faces = cascade.detectMultiScale(gray, scaleFactor=1.15, minNeighbors=5, minSize=(40, 40))
        if len(faces) > 0:
            fx, fy, fw, fh = max(faces, key=lambda b: b[2] * b[3])
            return SubjectBox(
                x=round(float(fx / w), 3),
                y=round(float(fy / h), 3),
                w=round(float(fw / w), 3),
                h=round(float(fh / h), 3),
                label="face",
            )

    # Fallback: center-weighted edge/contrast saliency for products or objects
    edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 50, 150)
    kernel = np.ones((15, 15), np.uint8)
    dilated = cv2.dilate(edges, kernel, iterations=2)
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        largest = max(contours, key=cv2.contourArea)
        if cv2.contourArea(largest) > (w * h * 0.02):
            sx, sy, sw, sh = cv2.boundingRect(largest)
            return SubjectBox(
                x=round(float(sx / w), 3),
                y=round(float(sy / h), 3),
                w=round(float(sw / w), 3),
                h=round(float(sh / h), 3),
                label="salient_subject",
            )

    return SubjectBox(x=0.25, y=0.25, w=0.5, h=0.45, label="center_default")


def choose_caption_zone(subject: SubjectBox) -> Literal["top", "middle", "bottom"]:
    """Pick the vertical caption zone with least overlap against subject & Reels UI.

    Vertical 9:16 Reels safe zones avoid the very top (<0.12) and very bottom (>0.78).
    Candidate caption bands:
      - top:    [0.14, 0.28]
      - middle: [0.43, 0.57]
      - bottom: [0.64, 0.78]
    """
    bands = {
        "bottom": (0.64, 0.78),
        "top": (0.14, 0.28),
        "middle": (0.43, 0.57),
    }
    sub_top = subject.y
    sub_bot = subject.y + subject.h

    def overlap(band: Tuple[float, float]) -> float:
        inter = max(0.0, min(band[1], sub_bot) - max(band[0], sub_top))
        return inter / max(band[1] - band[0], 1e-5)

    # Prefer bottom on ties because viewers expect subtitles near the lower third
    best_zone: Literal["top", "middle", "bottom"] = "bottom"
    best_score = overlap(bands["bottom"])
    for zone_name in ("top", "middle"):
        score = overlap(bands[zone_name])
        if score + 0.08 < best_score:
            best_score = score
            best_zone = zone_name  # type: ignore[assignment]
    return best_zone


def sample_clip_subject_and_zone(
    clip_path: Path,
) -> Tuple[SubjectBox, Literal["top", "middle", "bottom"]]:
    """Read the midpoint frame of a generated clip and compute subject box + safe caption zone."""
    cap = cv2.VideoCapture(str(clip_path))
    if not cap.isOpened():
        box = SubjectBox(x=0.25, y=0.25, w=0.5, h=0.45, label="fallback")
        return box, "bottom"
    try:
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 1)
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, total // 2))
        ok, frame = cap.read()
        if not ok or frame is None:
            box = SubjectBox(x=0.25, y=0.25, w=0.5, h=0.45, label="fallback")
            return box, "bottom"
        box = detect_subject_box(frame)
        return box, choose_caption_zone(box)
    finally:
        cap.release()


def score_reference_consistency(clip_path: Path, reference_image_path: Path) -> float:
    """Compute a [0..1] color + tonal consistency score between a shot and reference image."""
    ref = cv2.imread(str(reference_image_path))
    if ref is None:
        return 0.0
    cap = cv2.VideoCapture(str(clip_path))
    if not cap.isOpened():
        return 0.0
    try:
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 1)
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, total // 2))
        ok, frame = cap.read()
        if not ok or frame is None:
            return 0.0

        ref_hsv = cv2.cvtColor(cv2.resize(ref, (128, 128)), cv2.COLOR_BGR2HSV)
        frm_hsv = cv2.cvtColor(cv2.resize(frame, (128, 128)), cv2.COLOR_BGR2HSV)
        h1 = cv2.calcHist([ref_hsv], [0, 1], None, [16, 16], [0, 180, 0, 256])
        h2 = cv2.calcHist([frm_hsv], [0, 1], None, [16, 16], [0, 180, 0, 256])
        cv2.normalize(h1, h1)
        cv2.normalize(h2, h2)
        corr = float(cv2.compareHist(h1, h2, cv2.HISTCMP_CORREL))
        return round(max(0.0, min(1.0, (corr + 1.0) / 2.0)), 3)
    finally:
        cap.release()
