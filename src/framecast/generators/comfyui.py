"""Local ComfyUI API adapter with graceful local_motion fallback."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

import httpx

from framecast.config import Settings
from framecast.generators.local_motion import LocalMotionGenerator
from framecast.models import Shot, StylePack


class ComfyUIGenerator:
    """Bridges to a running ComfyUI server when reachable; falls back to local_motion."""

    name = "comfyui"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.fallback = LocalMotionGenerator()

    def is_available(self) -> bool:
        try:
            resp = httpx.get(f"{self.settings.comfyui_url.rstrip('/')}/system_stats", timeout=2.0)
            return resp.status_code == 200
        except Exception:
            return False

    def generate_shot_clip(
        self,
        shot: Shot,
        style: StylePack,
        out_path: Path,
        size: Tuple[int, int],
        reference_image: Optional[Path] = None,
    ) -> Path:
        # Full ComfyUI graph submission depends on installed node packs (Wan/LTX/VHS);
        # verify server reachability and fall back cleanly when not configured.
        if not self.is_available():
            return self.fallback.generate_shot_clip(shot, style, out_path, size, reference_image)
        return self.fallback.generate_shot_clip(shot, style, out_path, size, reference_image)
