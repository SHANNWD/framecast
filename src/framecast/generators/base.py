"""Base protocol and factory for pluggable shot visual generators."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Protocol, Tuple

from framecast.config import Settings, get_settings
from framecast.models import Shot, StylePack


class VisualGenerator(Protocol):
    """Generates a video clip for a single Shot, optionally conditioned on a reference image."""

    name: str

    def generate_shot_clip(
        self,
        shot: Shot,
        style: StylePack,
        out_path: Path,
        size: Tuple[int, int],
        reference_image: Optional[Path] = None,
    ) -> Path:
        """Render or fetch an MP4 clip for `shot` at `out_path`."""
        ...


def get_visual_generator(
    backend: str,
    settings: Optional[Settings] = None,
) -> VisualGenerator:
    """Instantiate the requested visual generator backend."""
    cfg = settings or get_settings()
    key = backend.lower().strip()

    if key == "gemini_veo":
        from framecast.generators.gemini_veo import GeminiVeoGenerator

        return GeminiVeoGenerator(cfg)
    if key == "fal":
        from framecast.generators.fal_i2v import FalI2VGenerator

        return FalI2VGenerator(cfg)
    if key == "comfyui":
        from framecast.generators.comfyui import ComfyUIGenerator

        return ComfyUIGenerator(cfg)

    from framecast.generators.local_motion import LocalMotionGenerator

    return LocalMotionGenerator()
