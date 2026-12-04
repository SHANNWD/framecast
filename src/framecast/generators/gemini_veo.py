"""Google Gemini / Veo image-to-video adapter with graceful local_motion fallback."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Optional, Tuple

from framecast.config import Settings
from framecast.generators.local_motion import LocalMotionGenerator
from framecast.models import Shot, StylePack


class GeminiVeoGenerator:
    """Calls Gemini Veo (`google-genai`) when GEMINI_API_KEY is configured."""

    name = "gemini_veo"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.fallback = LocalMotionGenerator()

    def generate_shot_clip(
        self,
        shot: Shot,
        style: StylePack,
        out_path: Path,
        size: Tuple[int, int],
        reference_image: Optional[Path] = None,
    ) -> Path:
        if not self.settings.gemini_api_key:
            return self.fallback.generate_shot_clip(shot, style, out_path, size, reference_image)

        try:
            from google import genai  # type: ignore
            from google.genai import types  # type: ignore

            client = genai.Client(api_key=self.settings.gemini_api_key)
            kwargs: dict = {
                "model": "veo-2.0-generate-001",
                "prompt": f"{shot.visual_prompt}. Camera: {shot.camera_motion}.",
                "config": types.GenerateVideosConfig(
                    aspect_ratio=style.aspect_ratio.value,
                    duration_seconds=max(5, min(8, int(round(shot.duration_seconds)))),
                ),
            }
            if reference_image and reference_image.is_file():
                kwargs["image"] = types.Image.from_file(location=str(reference_image))

            operation = client.models.generate_videos(**kwargs)
            while not operation.done:
                time.sleep(5)
                operation = client.operations.get(operation)

            generated = operation.response.generated_videos[0]
            client.files.download(file=generated.video)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            generated.video.save(str(out_path))
            return out_path
        except Exception:
            return self.fallback.generate_shot_clip(shot, style, out_path, size, reference_image)
