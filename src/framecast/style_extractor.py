"""Extract a reusable StylePack from any reference video (.mp4/.mov)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np

from framecast.models import (
    AspectRatio,
    AudioConfig,
    CaptionConfig,
    ColorGradeConfig,
    PacingConfig,
    StylePack,
)


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "cloned-style"


def _infer_aspect_ratio(width: int, height: int) -> AspectRatio:
    ratio = width / max(height, 1)
    if ratio < 0.8:
        return AspectRatio.PORTRAIT
    if ratio > 1.25:
        return AspectRatio.LANDSCAPE
    return AspectRatio.SQUARE


def _rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    r, g, b = [max(0, min(255, int(c))) for c in rgb]
    return f"#{r:02X}{g:02X}{b:02X}"


def extract_style_from_video(
    video_path: Path,
    name: str | None = None,
    cut_threshold: float = 28.0,
) -> StylePack:
    """Analyze a reference video for cut rhythm, aspect ratio, and color grade.

    Uses OpenCV histogram/frame-difference cut detection and HSV/LAB color stats
    so any creator Reel or short can be cloned into a portable StylePack JSON.
    """
    path = Path(video_path)
    if not path.is_file():
        raise FileNotFoundError(f"Reference video not found: {path}")

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open reference video: {path}")

    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
        if fps <= 0 or fps > 120:
            fps = 30.0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1080)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1920)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

        # Sample at ~6 fps for fast, accurate scene-cut & color extraction
        sample_stride = max(1, int(round(fps / 6.0)))
        prev_hist = None
        cut_times: List[float] = [0.0]
        luma_means: List[float] = []
        luma_stds: List[float] = []
        sat_means: List[float] = []
        warmth_vals: List[float] = []
        accent_candidates: List[np.ndarray] = []

        frame_idx = 0
        last_cut_t = 0.0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_idx % sample_stride == 0:
                t_sec = frame_idx / fps
                small = cv2.resize(frame, (160, 160))
                hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
                hist = cv2.calcHist([hsv], [0, 1], None, [16, 16], [0, 180, 0, 256])
                cv2.normalize(hist, hist)

                if prev_hist is not None:
                    diff = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CHISQR))
                    if diff > cut_threshold and (t_sec - last_cut_t) >= 0.7:
                        cut_times.append(t_sec)
                        last_cut_t = t_sec
                prev_hist = hist

                # Color statistics
                b, g, r = cv2.split(small.astype(np.float32) / 255.0)
                luma = 0.299 * r + 0.587 * g + 0.114 * b
                luma_means.append(float(np.mean(luma)))
                luma_stds.append(float(np.std(luma)))
                sat_means.append(float(np.mean(hsv[:, :, 1]) / 255.0))
                warmth_vals.append(float(np.mean(r - b)))

                # High-saturation pixels for accent color guess
                vivid_mask = (hsv[:, :, 1] > 140) & (hsv[:, :, 2] > 140)
                if np.any(vivid_mask):
                    rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
                    accent_candidates.append(np.mean(rgb_small[vivid_mask], axis=0))

            frame_idx += 1

        total_dur = max(frame_idx / fps, (total_frames / fps) if total_frames > 0 else 3.0)
    finally:
        cap.release()

    if len(cut_times) == 1:
        # No hard cuts detected; synthesize rhythmic 2.5s beats from video length
        step = max(1.6, min(3.2, total_dur / max(2, int(round(total_dur / 2.4)))))
        durations = [round(step, 2) for _ in range(max(3, int(round(total_dur / step))))]
    else:
        cut_times.append(total_dur)
        raw = [round(cut_times[i + 1] - cut_times[i], 2) for i in range(len(cut_times) - 1)]
        durations = [max(0.9, min(6.0, d)) for d in raw if d >= 0.5]
        if not durations:
            durations = [2.4, 2.4, 2.4]

    avg_shot = round(float(np.mean(durations)), 2)
    min_shot = round(float(np.min(durations)), 2)
    max_shot = round(float(np.max(durations)), 2)

    mean_luma = float(np.mean(luma_means)) if luma_means else 0.5
    mean_std = float(np.mean(luma_stds)) if luma_stds else 0.22
    mean_sat = float(np.mean(sat_means)) if sat_means else 0.45
    mean_warmth = float(np.mean(warmth_vals)) if warmth_vals else 0.0

    contrast = round(max(0.92, min(1.28, 0.95 + mean_std * 0.7)), 2)
    saturation = round(max(0.82, min(1.32, 0.88 + mean_sat * 0.65)), 2)
    brightness = round(max(0.92, min(1.12, 0.94 + (mean_luma - 0.42) * 0.3)), 2)
    warmth = round(max(-0.18, min(0.18, mean_warmth * 0.45)), 2)

    if accent_candidates:
        avg_accent = np.mean(np.vstack(accent_candidates), axis=0)
        accent_hex = _rgb_to_hex((int(avg_accent[0]), int(avg_accent[1]), int(avg_accent[2])))
    else:
        accent_hex = "#FFD60A"

    # Match pacing & color energy to best caption preset
    if avg_shot <= 2.3 and contrast >= 1.08:
        caption_preset = "hormozi-pop"
        transition = "zoom_punch"
        words_per_line = 2
        uppercase = True
    elif mean_warmth < -0.02 and contrast >= 1.12:
        caption_preset = "neon-glow"
        transition = "whip"
        words_per_line = 3
        uppercase = True
    elif avg_shot >= 3.2:
        caption_preset = "karaoke-pill"
        transition = "crossfade"
        words_per_line = 4
        uppercase = False
    else:
        caption_preset = "boxed-highlight"
        transition = "cut"
        words_per_line = 3
        uppercase = False

    pack_name = name or f"Cloned: {path.stem}"
    return StylePack(
        name=pack_name,
        slug=_slugify(pack_name),
        description=(
            f"Cloned from {path.name}: {len(durations)} shots, "
            f"{avg_shot:.1f}s avg cut, {caption_preset} captions."
        ),
        aspect_ratio=_infer_aspect_ratio(width, height),
        fps=min(60, max(24, int(round(fps)))),
        pacing=PacingConfig(
            avg_shot_seconds=avg_shot,
            min_shot_seconds=min_shot,
            max_shot_seconds=max_shot,
            shot_durations=durations[:10],
            transition=transition,
        ),
        color_grade=ColorGradeConfig(
            contrast=contrast,
            saturation=saturation,
            brightness=brightness,
            warmth=warmth,
            vignette=0.22 if contrast > 1.08 else 0.14,
            accent_hex=accent_hex,
        ),
        captions=CaptionConfig(
            preset=caption_preset,
            words_per_line=words_per_line,
            font_size=68 if caption_preset == "hormozi-pop" else 58,
            primary_color="#FFFFFF",
            active_color=accent_hex,
            bg_color="#09090BCC",
            uppercase=uppercase,
            subject_aware=True,
        ),
        audio=AudioConfig(
            tts_speed=1.08 if avg_shot < 2.5 else 1.0,
            bgm_ducking_db=-14.0,
            sfx_on_cuts=avg_shot < 2.8,
        ),
        source_video=str(path.name),
    )
