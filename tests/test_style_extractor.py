"""Tests for extracting a StylePack from a synthetic multi-cut reference video."""

from pathlib import Path

import cv2
import numpy as np

from framecast.style_extractor import extract_style_from_video


def _make_synthetic_reference_video(path: Path) -> Path:
    fps = 12
    w, h = 180, 320
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(path), fourcc, fps, (w, h))
    # 3 distinct visual scenes (~1.5s each) so cut detector sees 2 cuts
    colors = [(30, 40, 220), (220, 200, 30), (30, 210, 90)]
    for bgr in colors:
        frame = np.full((h, w, 3), bgr, dtype=np.uint8)
        for _ in range(18):
            writer.write(frame)
    writer.release()
    return path


def test_extract_style_from_video(tmp_path: Path) -> None:
    ref_vid = _make_synthetic_reference_video(tmp_path / "ref.mp4")
    pack = extract_style_from_video(ref_vid, name="My Cloned Style")
    assert pack.slug == "my-cloned-style"
    assert pack.aspect_ratio.value == "9:16"
    assert len(pack.pacing.shot_durations) >= 2
    assert pack.color_grade.accent_hex.startswith("#")
