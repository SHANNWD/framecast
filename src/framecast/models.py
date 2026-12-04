"""Core data models and StylePack discovery for FrameCast."""

from __future__ import annotations

import json
from enum import Enum
from pathlib import Path
from typing import Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, Field


class AspectRatio(str, Enum):
    """Supported output aspect ratios."""

    PORTRAIT = "9:16"
    LANDSCAPE = "16:9"
    SQUARE = "1:1"

    def dimensions(self, hd: bool = True) -> Tuple[int, int]:
        """Return (width, height) pixel dimensions."""
        if self == AspectRatio.PORTRAIT:
            return (1080, 1920) if hd else (720, 1280)
        if self == AspectRatio.LANDSCAPE:
            return (1920, 1080) if hd else (1280, 720)
        return (1080, 1080) if hd else (720, 720)


class PacingConfig(BaseModel):
    """Temporal pacing and cut rhythm extracted from a reference video or preset."""

    avg_shot_seconds: float = Field(default=2.4, ge=0.5, le=15.0)
    min_shot_seconds: float = Field(default=1.4, ge=0.4, le=10.0)
    max_shot_seconds: float = Field(default=3.6, ge=1.0, le=20.0)
    shot_durations: List[float] = Field(default_factory=lambda: [2.0, 2.4, 2.2, 2.6, 2.4])
    transition: Literal["cut", "crossfade", "zoom_punch", "whip"] = "zoom_punch"


class ColorGradeConfig(BaseModel):
    """Color look & feel parameters."""

    contrast: float = Field(default=1.08, ge=0.5, le=2.0)
    saturation: float = Field(default=1.10, ge=0.0, le=2.5)
    brightness: float = Field(default=1.00, ge=0.5, le=1.6)
    warmth: float = Field(default=0.0, ge=-0.4, le=0.4)
    vignette: float = Field(default=0.20, ge=0.0, le=0.8)
    accent_hex: str = "#FFD60A"


class CaptionConfig(BaseModel):
    """Kinetic caption styling & subject-aware placement settings."""

    preset: Literal[
        "hormozi-pop",
        "karaoke-pill",
        "neon-glow",
        "minimal-serif",
        "boxed-highlight",
        "glass-card",
        "gradient-wave",
        "retro-arcade",
        "typewriter-mono",
        "split-bicolor",
        "comic-burst",
        "editorial-quote",
        "cyber-hud",
        "cinematic-letterbox",
        "chalk-sketch",
    ] = "hormozi-pop"
    words_per_line: int = Field(default=3, ge=1, le=8)
    font_size: int = Field(default=64, ge=24, le=140)
    primary_color: str = "#FFFFFF"
    active_color: str = "#FFD60A"
    bg_color: str = "#000000CC"
    uppercase: bool = True
    subject_aware: bool = True


class AudioConfig(BaseModel):
    """Narration speed and mix parameters."""

    tts_speed: float = Field(default=1.05, ge=0.75, le=1.4)
    bgm_ducking_db: float = Field(default=-14.0, ge=-30.0, le=0.0)
    sfx_on_cuts: bool = True


class StylePack(BaseModel):
    """Portable, shareable viral editing style specification."""

    name: str
    slug: str
    description: str = ""
    aspect_ratio: AspectRatio = AspectRatio.PORTRAIT
    fps: int = Field(default=30, ge=15, le=60)
    pacing: PacingConfig = Field(default_factory=PacingConfig)
    color_grade: ColorGradeConfig = Field(default_factory=ColorGradeConfig)
    captions: CaptionConfig = Field(default_factory=CaptionConfig)
    audio: AudioConfig = Field(default_factory=AudioConfig)
    source_video: Optional[str] = None


class WordTiming(BaseModel):
    """Word-level speech timestamp for kinetic caption rendering."""

    word: str
    start: float = Field(ge=0.0)
    end: float = Field(ge=0.0)


class SubjectBox(BaseModel):
    """Normalized bounding box [0..1] of detected face/product subject."""

    x: float = Field(ge=0.0, le=1.0)
    y: float = Field(ge=0.0, le=1.0)
    w: float = Field(ge=0.0, le=1.0)
    h: float = Field(ge=0.0, le=1.0)
    label: str = "subject"


class Shot(BaseModel):
    """Single scene in a directed storyboard."""

    index: int
    role: Literal["hook", "body", "proof", "cta"] = "body"
    scene_type: Literal[
        "hero_reveal",
        "feature_callout",
        "detail_zoom",
        "metric_proof",
        "editorial_quote",
        "cta_end",
    ] = "hero_reveal"
    duration_seconds: float = Field(default=2.4, ge=0.6, le=15.0)
    narration: str
    headline: str = ""
    subtext: str = ""
    callouts: List[str] = Field(default_factory=list)
    metric_value: Optional[str] = None
    metric_label: Optional[str] = None
    visual_prompt: str
    camera_motion: Literal["push_in", "pull_out", "pan_left", "pan_right", "ken_burns", "static"] = "push_in"
    reference_image_index: Optional[int] = 0
    overlay_label: Optional[str] = None
    clip_path: Optional[str] = None
    subject_box: Optional[SubjectBox] = None
    caption_zone: Literal["top", "middle", "bottom"] = "bottom"
    qa_score: Optional[float] = None


class Storyboard(BaseModel):
    """Complete multi-shot blueprint produced by the Director."""

    title: str
    idea: str
    style_slug: str
    full_script: str
    shots: List[Shot]
    reference_images: List[str] = Field(default_factory=list)


class ProjectRequest(BaseModel):
    """User input payload combining Idea + Reference Image(s) + Style Source."""

    idea: str = Field(min_length=3)
    reference_images: List[str] = Field(default_factory=list)
    reference_video: Optional[str] = None
    style_pack: str = "hormozi-punch"
    aspect_ratio: Optional[AspectRatio] = None
    target_duration: Optional[float] = Field(default=None, ge=5.0, le=90.0)
    visual_backend: str = "auto"
    tts_backend: str = "edge"
    tts_voice: str = "andrew-creator-warm"
    sfx_backend: str = "auto"
    auto_bgm: bool = False
    bgm_path: Optional[str] = None
    safe_zone_hud: bool = False
    hd: bool = False


def _style_pack_dirs(extra_dir: Optional[Path] = None) -> List[Path]:
    dirs: List[Path] = []
    if extra_dir:
        dirs.append(extra_dir)
    cwd_packs = Path("style_packs")
    if cwd_packs.exists():
        dirs.append(cwd_packs)
    bundled = Path(__file__).resolve().parent / "bundled_style_packs"
    if bundled.exists():
        dirs.append(bundled)
    # Also check repo-root relative to src/framecast/models.py
    repo_packs = Path(__file__).resolve().parents[2] / "style_packs"
    if repo_packs.exists():
        dirs.append(repo_packs)
    return dirs


def list_style_packs(extra_dir: Optional[Path] = None) -> Dict[str, StylePack]:
    """Discover all available StylePacks keyed by slug."""
    found: Dict[str, StylePack] = {}
    for directory in _style_pack_dirs(extra_dir):
        if not directory.is_dir():
            continue
        for file in sorted(directory.glob("*.json")):
            try:
                pack = StylePack.model_validate_json(file.read_text(encoding="utf-8"))
                found.setdefault(pack.slug, pack)
            except Exception:
                continue
    return found


def load_style_pack(name_or_path: str, extra_dir: Optional[Path] = None) -> StylePack:
    """Load a StylePack by JSON path or built-in slug."""
    candidate = Path(name_or_path)
    if candidate.is_file():
        return StylePack.model_validate_json(candidate.read_text(encoding="utf-8"))

    packs = list_style_packs(extra_dir)
    if name_or_path in packs:
        return packs[name_or_path]

    available = ", ".join(sorted(packs.keys())) or "none"
    raise FileNotFoundError(f"StylePack '{name_or_path}' not found. Available: {available}")


def save_style_pack(pack: StylePack, path: Path) -> Path:
    """Persist a StylePack to JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(pack.model_dump(mode="json"), indent=2), encoding="utf-8")
    return path
