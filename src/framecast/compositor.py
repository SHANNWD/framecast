"""Multi-shot video compositor: color grading, transitions, kinetic captions, and muxing."""

from __future__ import annotations

import math
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple

import cv2
import numpy as np

from framecast.captions import group_words_into_phrases, render_caption_overlay
from framecast.ffmpeg_utils import get_ffmpeg_exe, mux_video_and_audio
from framecast.models import ColorGradeConfig, Shot, StylePack, WordTiming


def _vignette_mask(width: int, height: int, strength: float) -> np.ndarray:
    if strength <= 0.01:
        return np.ones((height, width, 1), dtype=np.float32)
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (xx - width / 2.0) / (width / 2.0)
    ny = (yy - height / 2.0) / (height / 2.0)
    dist = np.sqrt(nx * nx + ny * ny)
    mask = 1.0 - np.clip((dist - 0.55) * strength * 1.15, 0.0, 0.75)
    return mask[..., None].astype(np.float32)


def _build_channel_lut(grade: ColorGradeConfig) -> np.ndarray:
    """Precompute a 256-entry BGR LUT for contrast, brightness, and warmth."""
    x = np.arange(256, dtype=np.float32) / 255.0
    base = (x - 0.5) * grade.contrast + 0.5 * grade.brightness
    b = np.clip((base - grade.warmth * 0.25) * 255.0, 0, 255).astype(np.uint8)
    g = np.clip(base * 255.0, 0, 255).astype(np.uint8)
    r = np.clip((base + grade.warmth * 0.25) * 255.0, 0, 255).astype(np.uint8)
    return np.stack([b, g, r], axis=1)


def _apply_color_grade(
    frame_bgr: np.ndarray,
    grade: ColorGradeConfig,
    vignette: np.ndarray,
    lut: Optional[np.ndarray] = None,
) -> np.ndarray:
    if lut is not None:
        graded = np.empty_like(frame_bgr)
        graded[:, :, 0] = lut[frame_bgr[:, :, 0], 0]
        graded[:, :, 1] = lut[frame_bgr[:, :, 1], 1]
        graded[:, :, 2] = lut[frame_bgr[:, :, 2], 2]
    else:
        graded = frame_bgr

    if abs(grade.saturation - 1.0) > 0.03:
        hsv = cv2.cvtColor(graded, cv2.COLOR_BGR2HSV)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1].astype(np.float32) * grade.saturation, 0, 255).astype(np.uint8)
        graded = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    if grade.vignette > 0.01:
        graded = (graded.astype(np.float32) * vignette).astype(np.uint8)
    return graded


def _read_shot_frames(
    clip_path: Path,
    target_frames: int,
    size: Tuple[int, int],
) -> List[np.ndarray]:
    """Read and resize/crop frames from a shot clip to exact target frame count."""
    w, h = size
    cap = cv2.VideoCapture(str(clip_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open clip: {clip_path}")

    raw_frames: List[np.ndarray] = []
    try:
        while True:
            ok, frm = cap.read()
            if not ok:
                break
            fh, fw = frm.shape[:2]
            if (fw, fh) != (w, h):
                scale = max(w / fw, h / fh)
                resized = cv2.resize(frm, (int(round(fw * scale)), int(round(fh * scale))))
                x0 = max(0, (resized.shape[1] - w) // 2)
                y0 = max(0, (resized.shape[0] - h) // 2)
                frm = resized[y0 : y0 + h, x0 : x0 + w]
            raw_frames.append(frm)
    finally:
        cap.release()

    if not raw_frames:
        raise RuntimeError(f"Clip had zero frames: {clip_path}")

    # Resample to exact target_frames
    result: List[np.ndarray] = []
    for i in range(target_frames):
        src_idx = min(len(raw_frames) - 1, int(i * len(raw_frames) / max(1, target_frames)))
        result.append(raw_frames[src_idx])
    return result


def _apply_entry_transition(
    prev_tail: Optional[np.ndarray],
    curr_frame: np.ndarray,
    frame_in_shot: int,
    trans_frames: int,
    transition: str,
) -> np.ndarray:
    if prev_tail is None or frame_in_shot >= trans_frames or transition == "cut":
        return curr_frame

    alpha = (frame_in_shot + 1) / max(1, trans_frames)
    if transition == "crossfade":
        return cv2.addWeighted(prev_tail, 1.0 - alpha, curr_frame, alpha, 0)

    h, w = curr_frame.shape[:2]
    if transition == "zoom_punch":
        scale = 1.0 + 0.14 * (1.0 - math.sin(alpha * math.pi / 2))
        nw, nh = int(w / scale), int(h / scale)
        x0, y0 = (w - nw) // 2, (h - nh) // 2
        return cv2.resize(curr_frame[y0 : y0 + nh, x0 : x0 + nw], (w, h), interpolation=cv2.INTER_LINEAR)

    if transition == "whip":
        shift = int((1.0 - alpha) * w * 0.35)
        out = curr_frame.copy()
        if shift > 0 and shift < w:
            out[:, shift:] = curr_frame[:, : w - shift]
            out[:, :shift] = prev_tail[:, w - shift :]
        return out

    return curr_frame


def compose_video(
    shots: List[Shot],
    style: StylePack,
    words: List[WordTiming],
    audio_path: Optional[Path],
    output_path: Path,
    work_dir: Path,
    hd: bool = False,
    safe_zone_hud: bool = False,
) -> Path:
    """Assemble graded shot clips, kinetic captions, and mixed audio into final MP4."""
    w, h = style.aspect_ratio.dimensions(hd=hd)
    fps = style.fps
    vignette = _vignette_mask(w, h, style.color_grade.vignette)
    lut = _build_channel_lut(style.color_grade)
    phrases = group_words_into_phrases(words, words_per_line=style.captions.words_per_line)

    video_only = work_dir / "video_only.mp4"
    video_only.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        get_ffmpeg_exe(),
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-preset",
        "fast" if hd else "veryfast",
        "-crf",
        "19",
        "-pix_fmt",
        "yuv420p",
        str(video_only),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    trans_frames = max(3, int(round(fps * 0.22)))
    prev_tail: Optional[np.ndarray] = None
    global_frame = 0

    try:
        for shot in shots:
            if not shot.clip_path or not Path(shot.clip_path).is_file():
                raise FileNotFoundError(f"Missing clip for shot {shot.index}: {shot.clip_path}")

            n_frames = max(1, int(round(shot.duration_seconds * fps)))
            frames = _read_shot_frames(Path(shot.clip_path), n_frames, (w, h))

            for local_idx, raw in enumerate(frames):
                graded = _apply_color_grade(raw, style.color_grade, vignette, lut)
                blended = _apply_entry_transition(
                    prev_tail,
                    graded,
                    local_idx,
                    trans_frames,
                    style.pacing.transition,
                )
                t_sec = global_frame / float(fps)
                zone = shot.caption_zone if style.captions.subject_aware else "bottom"
                final_frame = render_caption_overlay(
                    blended,
                    t_sec=t_sec,
                    phrases=phrases,
                    cfg=style.captions,
                    zone=zone,
                    badge_text=shot.overlay_label,
                    safe_zone_hud=safe_zone_hud,
                )
                proc.stdin.write(final_frame.tobytes())
                global_frame += 1

            prev_tail = _apply_color_grade(frames[-1], style.color_grade, vignette, lut)
    finally:
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        code = proc.wait()
        if code != 0:
            raise RuntimeError(f"Compositor FFmpeg render failed: {stderr}")

    total_duration = global_frame / float(fps)
    return mux_video_and_audio(
        video_path=video_only,
        audio_path=audio_path,
        output_path=output_path,
        duration_seconds=total_duration,
    )
