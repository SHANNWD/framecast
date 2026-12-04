"""Kinetic subject-aware caption renderer and Reels safe-zone HUD overlay."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Literal, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from framecast.models import CaptionConfig, WordTiming


@dataclass
class CaptionPhrase:
    """Group of word timings displayed together as one kinetic line."""

    words: List[WordTiming]
    start: float
    end: float


def _parse_rgba(hex_color: str, default_alpha: int = 255) -> Tuple[int, int, int, int]:
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) == 6:
        return (
            int(cleaned[0:2], 16),
            int(cleaned[2:4], 16),
            int(cleaned[4:6], 16),
            default_alpha,
        )
    if len(cleaned) == 8:
        return (
            int(cleaned[0:2], 16),
            int(cleaned[2:4], 16),
            int(cleaned[4:6], 16),
            int(cleaned[6:8], 16),
        )
    return (255, 255, 255, default_alpha)


@lru_cache(maxsize=16)
def _load_caption_font(size: int, serif: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "C:/Windows/Fonts/georgiab.ttf",
            "C:/Windows/Fonts/timesbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        ]
        if serif
        else [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/impact.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        ]
    )
    for path in candidates:
        if Path(path).is_file():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def group_words_into_phrases(
    words: List[WordTiming],
    words_per_line: int = 3,
) -> List[CaptionPhrase]:
    """Chunk word timings into short kinetic caption phrases."""
    if not words:
        return []
    phrases: List[CaptionPhrase] = []
    step = max(1, words_per_line)
    for i in range(0, len(words), step):
        chunk = words[i : i + step]
        phrases.append(
            CaptionPhrase(
                words=chunk,
                start=chunk[0].start,
                end=chunk[-1].end + 0.12,
            )
        )
    return phrases


def _zone_center_y(height: int, zone: Literal["top", "middle", "bottom"]) -> int:
    if zone == "top":
        return int(height * 0.21)
    if zone == "middle":
        return int(height * 0.50)
    return int(height * 0.72)


_OVERLAY_CACHE: Dict[Tuple[object, ...], Tuple[np.ndarray, np.ndarray]] = {}


def render_caption_overlay(
    frame_bgr: np.ndarray,
    t_sec: float,
    phrases: List[CaptionPhrase],
    cfg: CaptionConfig,
    zone: Literal["top", "middle", "bottom"] = "bottom",
    badge_text: Optional[str] = None,
    safe_zone_hud: bool = False,
) -> np.ndarray:
    """Render kinetic captions, optional HUD badge, and safe-zone guide onto a BGR frame."""
    h, w = frame_bgr.shape[:2]

    active_phrase: Optional[CaptionPhrase] = None
    for ph in phrases:
        if ph.start <= t_sec <= ph.end:
            active_phrase = ph
            break

    if active_phrase is None and not badge_text and not safe_zone_hud:
        return frame_bgr

    active_word_idx = -1
    pop_stage = 0
    if active_phrase is not None:
        for w_idx, wt in enumerate(active_phrase.words):
            if wt.start <= t_sec <= wt.end:
                active_word_idx = w_idx
                if cfg.preset in {"hormozi-pop", "boxed-highlight"}:
                    pop_stage = 2 if (t_sec - wt.start) < 0.12 else 1
                break

    phrase_sig = (
        tuple(wt.word for wt in active_phrase.words)
        if active_phrase is not None
        else ()
    )
    cache_key = (
        w,
        h,
        phrase_sig,
        active_word_idx,
        pop_stage,
        zone,
        badge_text or "",
        safe_zone_hud,
        cfg.preset,
        cfg.primary_color,
        cfg.active_color,
        cfg.bg_color,
        cfg.uppercase,
        cfg.font_size,
    )
    cached = _OVERLAY_CACHE.get(cache_key)
    if cached is not None:
        alpha, ov_bgr = cached
        blended = frame_bgr.astype(np.float32) * (1.0 - alpha) + ov_bgr * alpha
        return np.clip(blended, 0, 255).astype(np.uint8)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")

    # Optional Instagram Reels / TikTok safe-zone preview overlay
    if safe_zone_hud:
        # Top status / bottom caption dead-zone shading
        draw.rectangle([0, 0, w, int(h * 0.12)], fill=(239, 68, 68, 48))
        draw.rectangle([0, int(h * 0.79), w, h], fill=(239, 68, 68, 48))
        # Right-side Reels interaction icons column
        draw.rectangle([int(w * 0.85), int(h * 0.42), w, int(h * 0.79)], fill=(239, 68, 68, 48))
        hud_font = _load_caption_font(max(18, int(w * 0.022)))
        draw.text((24, int(h * 0.05)), "REELS SAFE-ZONE HUD (TOP UI)", font=hud_font, fill=(255, 255, 255, 210))
        draw.text((24, int(h * 0.81)), "REELS UI DEAD ZONE (CAPTIONS AVOID THIS)", font=hud_font, fill=(255, 255, 255, 210))

    # Optional shot HUD label pill in upper-left safe zone
    if badge_text:
        b_font = _load_caption_font(max(20, int(w * 0.025)))
        label = badge_text.upper()
        bbox = draw.textbbox((0, 0), label, font=b_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        bx0, by0 = int(w * 0.06), int(h * 0.13)
        draw.rounded_rectangle(
            [bx0, by0, bx0 + tw + 34, by0 + th + 20],
            radius=16,
            fill=(15, 23, 42, 185),
            outline=_parse_rgba(cfg.active_color, 210),
            width=2,
        )
        draw.text((bx0 + 17, by0 + 9), label, font=b_font, fill=(255, 255, 255, 245))

    if active_phrase is not None:
        scale_factor = w / 1080.0
        base_font_size = max(24, int(cfg.font_size * scale_factor))
        is_serif = cfg.preset == "minimal-serif"
        base_font = _load_caption_font(base_font_size, serif=is_serif)

        primary_rgba = _parse_rgba(cfg.primary_color, 255)
        active_rgba = _parse_rgba(cfg.active_color, 255)
        bg_rgba = _parse_rgba(cfg.bg_color, 200)

        # Measure each word token
        tokens: List[Dict[str, object]] = []
        gap = max(10, int(base_font_size * 0.28))
        total_w = 0
        max_h = 0

        for wt in active_phrase.words:
            text = wt.word.upper() if cfg.uppercase else wt.word
            is_active = wt.start <= t_sec <= wt.end
            pop = 1.0
            if is_active and cfg.preset in {"hormozi-pop", "boxed-highlight"}:
                elapsed = max(0.0, t_sec - wt.start)
                pop = 1.14 if elapsed < 0.12 else 1.08

            w_font = _load_caption_font(int(round(base_font_size * pop)), serif=is_serif) if pop > 1.0 else base_font
            bbox = draw.textbbox((0, 0), text, font=w_font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            tokens.append({
                "text": text,
                "active": is_active,
                "font": w_font,
                "w": tw,
                "h": th,
                "oy": bbox[1],
            })
            total_w += tw
            max_h = max(max_h, th)

        total_w += gap * max(0, len(tokens) - 1)
        center_y = _zone_center_y(h, zone)
        start_x = int((w - total_w) / 2)
        base_y = int(center_y - max_h / 2)

        # Phrase backdrop for karaoke-pill / minimal-serif
        if cfg.preset in {"karaoke-pill", "minimal-serif"}:
            pad_x = int(26 * scale_factor)
            pad_y = int(16 * scale_factor)
            draw.rounded_rectangle(
                [start_x - pad_x, base_y - pad_y, start_x + total_w + pad_x, base_y + max_h + pad_y],
                radius=int(22 * scale_factor),
                fill=bg_rgba,
            )

        # Glow layer for neon-glow preset
        glow_layer: Optional[Image.Image] = None
        glow_draw: Optional[ImageDraw.ImageDraw] = None
        if cfg.preset == "neon-glow":
            glow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            glow_draw = ImageDraw.Draw(glow_layer, "RGBA")

        x_cursor = start_x
        stroke_w = max(2, int(4 * scale_factor)) if cfg.preset in {"hormozi-pop", "neon-glow"} else max(1, int(2 * scale_factor))

        for tok in tokens:
            txt = str(tok["text"])
            is_active = bool(tok["active"])
            w_font = tok["font"]
            tw = int(tok["w"])  # type: ignore[arg-type]
            th = int(tok["h"])  # type: ignore[arg-type]
            oy = int(tok["oy"])  # type: ignore[arg-type]
            wy = int(center_y - th / 2) - oy

            if is_active and cfg.preset in {"boxed-highlight", "karaoke-pill"}:
                px = int(12 * scale_factor)
                py = int(8 * scale_factor)
                draw.rounded_rectangle(
                    [x_cursor - px, int(center_y - th / 2) - py, x_cursor + tw + px, int(center_y + th / 2) + py],
                    radius=int(14 * scale_factor),
                    fill=active_rgba,
                )
                txt_color = (12, 14, 20, 255)
            else:
                txt_color = active_rgba if is_active else primary_rgba

            if glow_draw is not None and is_active:
                glow_draw.text((x_cursor, wy), txt, font=w_font, fill=active_rgba)

            # Soft drop shadow
            draw.text(
                (x_cursor + int(3 * scale_factor), wy + int(4 * scale_factor)),
                txt,
                font=w_font,
                fill=(0, 0, 0, 185),
            )
            draw.text(
                (x_cursor, wy),
                txt,
                font=w_font,
                fill=txt_color,
                stroke_width=0 if (is_active and cfg.preset in {"boxed-highlight", "karaoke-pill"}) else stroke_w,
                stroke_fill=(0, 0, 0, 240),
            )
            x_cursor += tw + gap

        if glow_layer is not None:
            blurred_glow = glow_layer.filter(ImageFilter.GaussianBlur(radius=max(4, int(10 * scale_factor))))
            overlay = Image.alpha_composite(blurred_glow, overlay)

    # Fast alpha composite onto BGR frame (and cache overlay for consecutive frames)
    ov_np = np.array(overlay)
    alpha = ov_np[:, :, 3:4].astype(np.float32) / 255.0
    ov_bgr = ov_np[:, :, 2::-1].astype(np.float32)
    if len(_OVERLAY_CACHE) > 64:
        _OVERLAY_CACHE.clear()
    _OVERLAY_CACHE[cache_key] = (alpha, ov_bgr)
    blended = frame_bgr.astype(np.float32) * (1.0 - alpha) + ov_bgr * alpha
    return np.clip(blended, 0, 255).astype(np.uint8)
