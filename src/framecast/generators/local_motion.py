"""Zero-GPU local motion generator: renders distinct multi-scene graphics + 2.5D camera motion."""

from __future__ import annotations

import hashlib
import math
import subprocess
from pathlib import Path
from typing import Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from framecast.ffmpeg_utils import get_ffmpeg_exe
from framecast.models import Shot, StylePack


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    cleaned = hex_color.lstrip("#")
    if len(cleaned) < 6:
        return (255, 214, 10)
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    for path in candidates:
        if Path(path).is_file():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _build_procedural_canvas(
    shot: Shot,
    style: StylePack,
    size: Tuple[int, int],
) -> np.ndarray:
    """Create a rich, moody procedural background canvas when no reference image is given."""
    w, h = size
    cw, ch = int(w * 1.25), int(h * 1.25)
    seed = int(hashlib.md5(f"{shot.index}:{shot.visual_prompt}".encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)

    accent = _hex_to_rgb(style.color_grade.accent_hex)
    base_dark = np.array([10, 12, 20], dtype=np.float32)

    yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
    nx = xx / max(cw, 1)
    ny = yy / max(ch, 1)

    cx1, cy1 = float(rng.uniform(0.25, 0.75)), float(rng.uniform(0.2, 0.55))
    dist1 = np.sqrt((nx - cx1) ** 2 + (ny - cy1) ** 2)
    glow1 = np.exp(-dist1 * 3.2)[..., None] * np.array(accent, dtype=np.float32) * 0.55

    cx2, cy2 = 1.0 - cx1, min(0.85, cy1 + 0.35)
    dist2 = np.sqrt((nx - cx2) ** 2 + (ny - cy2) ** 2)
    glow2 = np.exp(-dist2 * 3.0)[..., None] * np.array([56, 189, 248], dtype=np.float32) * 0.32

    canvas_rgb = np.clip(base_dark + glow1 + glow2, 0, 255).astype(np.uint8)
    pil_img = Image.fromarray(canvas_rgb, mode="RGB").filter(ImageFilter.GaussianBlur(radius=0.3))
    return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)


def _prepare_reference_canvas(ref_path: Path, size: Tuple[int, int]) -> np.ndarray:
    """Create a cover-fitted oversampled canvas from a reference image, with ambient fill."""
    w, h = size
    cw, ch = int(w * 1.24), int(h * 1.24)

    img = cv2.imread(str(ref_path))
    if img is None:
        raise FileNotFoundError(f"Could not read reference image: {ref_path}")

    ih, iw = img.shape[:2]
    bg_scale = max(cw / iw, ch / ih)
    bg = cv2.resize(img, (int(iw * bg_scale), int(ih * bg_scale)), interpolation=cv2.INTER_AREA)
    bx = (bg.shape[1] - cw) // 2
    by = (bg.shape[0] - ch) // 2
    bg_crop = cv2.GaussianBlur(bg[by : by + ch, bx : bx + cw], (55, 55), 0)
    bg_crop = (bg_crop.astype(np.float32) * 0.45).astype(np.uint8)

    fg_scale = min((cw * 0.88) / iw, (ch * 0.84) / ih)
    if max(cw / iw, ch / ih) / max(fg_scale, 1e-5) < 1.35:
        fg_scale = max(cw / iw, ch / ih)
        fg = cv2.resize(img, (int(iw * fg_scale), int(ih * fg_scale)), interpolation=cv2.INTER_LANCZOS4)
        fx = (fg.shape[1] - cw) // 2
        fy = (fg.shape[0] - ch) // 2
        return fg[fy : fy + ch, fx : fx + cw]

    fg = cv2.resize(img, (int(iw * fg_scale), int(ih * fg_scale)), interpolation=cv2.INTER_LANCZOS4)
    ox = (cw - fg.shape[1]) // 2
    oy = (ch - fg.shape[0]) // 2
    bg_crop[oy : oy + fg.shape[0], ox : ox + fg.shape[1]] = fg
    return bg_crop


def _build_scene_graphic_layer(
    shot: Shot,
    style: StylePack,
    size: Tuple[int, int],
) -> Optional[Tuple[np.ndarray, np.ndarray]]:
    """Build a static scene-specific graphic overlay (cards, callouts, metrics) for distinct layouts."""
    w, h = size
    accent = _hex_to_rgb(style.color_grade.accent_hex)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")

    title_font = _load_font(max(24, int(w * 0.045)))
    sub_font = _load_font(max(18, int(w * 0.030)))
    metric_font = _load_font(max(44, int(w * 0.11)))

    if shot.scene_type == "feature_callout":
        items = (shot.callouts or [shot.headline or "Precision Craft"])[:3]
        y_pos = int(h * 0.24)
        for item in items:
            draw.rounded_rectangle(
                [int(w * 0.08), y_pos, int(w * 0.92), y_pos + int(h * 0.068)],
                radius=18,
                fill=(12, 16, 26, 200),
                outline=(*accent, 210),
                width=2,
            )
            draw.ellipse(
                [int(w * 0.11), y_pos + int(h * 0.025), int(w * 0.11) + 14, y_pos + int(h * 0.025) + 14],
                fill=(*accent, 255),
            )
            draw.text((int(w * 0.15), y_pos + int(h * 0.017)), item[:30], font=sub_font, fill=(248, 250, 252, 245))
            y_pos += int(h * 0.082)

    elif shot.scene_type == "metric_proof":
        box_y0, box_y1 = int(h * 0.26), int(h * 0.50)
        draw.rounded_rectangle(
            [int(w * 0.10), box_y0, int(w * 0.90), box_y1],
            radius=24,
            fill=(10, 14, 24, 215),
            outline=(*accent, 230),
            width=3,
        )
        lbl = (shot.metric_label or "BENCHMARK").upper()
        val = str(shot.metric_value or "30 SEC")
        draw.text((int(w * 0.16), box_y0 + 22), lbl, font=sub_font, fill=(*accent, 255))
        draw.text((int(w * 0.16), box_y0 + int((box_y1 - box_y0) * 0.30)), val, font=metric_font, fill=(255, 255, 255, 255))
        if shot.headline:
            draw.text((int(w * 0.16), box_y1 - 46), shot.headline[:28], font=sub_font, fill=(203, 213, 225, 240))

    elif shot.scene_type in {"hero_reveal", "editorial_quote", "cta_end"} and shot.headline:
        card_y0 = int(h * 0.22) if shot.scene_type == "editorial_quote" else int(h * 0.50)
        card_y1 = card_y0 + int(h * 0.11)
        draw.rounded_rectangle(
            [int(w * 0.08), card_y0, int(w * 0.92), card_y1],
            radius=20,
            fill=(12, 15, 24, 195),
            outline=(*accent, 200),
            width=2,
        )
        draw.text((int(w * 0.12), card_y0 + 18), shot.headline[:26], font=title_font, fill=(255, 255, 255, 250))
        if shot.subtext:
            draw.text((int(w * 0.12), card_y0 + int(h * 0.058)), shot.subtext[:34], font=sub_font, fill=(*accent, 255))
    else:
        return None

    ov_np = np.array(overlay)
    alpha = ov_np[:, :, 3:4].astype(np.float32) / 255.0
    ov_bgr = ov_np[:, :, 2::-1].astype(np.float32)
    return alpha, ov_bgr


def _ease_in_out(t: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


class LocalMotionGenerator:
    """Zero-GPU 2.5D camera-motion animator with distinct multi-scene graphics."""

    name = "local_motion"

    def generate_shot_clip(
        self,
        shot: Shot,
        style: StylePack,
        out_path: Path,
        size: Tuple[int, int],
        reference_image: Optional[Path] = None,
    ) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        w, h = size
        fps = style.fps
        total_frames = max(1, int(round(shot.duration_seconds * fps)))

        if reference_image and reference_image.is_file():
            canvas = _prepare_reference_canvas(reference_image, size)
        else:
            canvas = _build_procedural_canvas(shot, style, size)

        graphic_layer = _build_scene_graphic_layer(shot, style, size)

        ch, cw = canvas.shape[:2]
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
            "veryfast",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            str(out_path),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None

        try:
            for idx in range(total_frames):
                p = _ease_in_out(idx / max(1, total_frames - 1))
                motion = shot.camera_motion

                if shot.scene_type == "detail_zoom":
                    zoom = 1.24 + 0.16 * p
                    cx, cy = 0.52 - 0.04 * p, 0.46 + 0.04 * p
                elif motion == "push_in":
                    zoom = 1.0 + 0.14 * p
                    cx, cy = 0.5, 0.48
                elif motion == "pull_out":
                    zoom = 1.14 - 0.14 * p
                    cx, cy = 0.5, 0.5
                elif motion == "pan_left":
                    zoom = 1.10
                    cx, cy = 0.56 - 0.12 * p, 0.5
                elif motion == "pan_right":
                    zoom = 1.10
                    cx, cy = 0.44 + 0.12 * p, 0.5
                elif motion == "ken_burns":
                    zoom = 1.04 + 0.10 * p
                    cx, cy = 0.46 + 0.08 * p, 0.46 + 0.06 * p
                else:
                    zoom = 1.02
                    cx, cy = 0.5, 0.5

                crop_w = min(cw, int(round(cw / (1.24 * zoom))))
                crop_h = min(ch, int(round(crop_w * (h / w))))
                x0 = int(max(0, min(cw - crop_w, cx * cw - crop_w / 2)))
                y0 = int(max(0, min(ch - crop_h, cy * ch - crop_h / 2)))
                cropped = canvas[y0 : y0 + crop_h, x0 : x0 + crop_w]
                frame = cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LINEAR)

                if graphic_layer is not None:
                    alpha, ov_bgr = graphic_layer
                    # Subtle fade-in over first 6 frames
                    fade = min(1.0, (idx + 1) / 6.0)
                    a = alpha * fade
                    frame = np.clip(
                        frame.astype(np.float32) * (1.0 - a) + ov_bgr * a,
                        0,
                        255,
                    ).astype(np.uint8)

                proc.stdin.write(frame.tobytes())
        finally:
            proc.stdin.close()
            stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
            code = proc.wait()
            if code != 0:
                raise RuntimeError(f"FFmpeg shot render failed: {stderr}")

        return out_path
