"""Fal.ai (Wan / Kling) image-to-video adapter with graceful local_motion fallback."""

from __future__ import annotations

import base64
import time
from pathlib import Path
from typing import Optional, Tuple

import httpx

from framecast.config import Settings
from framecast.generators.local_motion import LocalMotionGenerator
from framecast.models import Shot, StylePack


class FalI2VGenerator:
    """Submits image-to-video jobs to Fal queue API when FAL_KEY is set."""

    name = "fal"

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
        if not self.settings.fal_key:
            return self.fallback.generate_shot_clip(shot, style, out_path, size, reference_image)

        try:
            headers = {
                "Authorization": f"Key {self.settings.fal_key}",
                "Content-Type": "application/json",
            }
            payload: dict = {"prompt": shot.visual_prompt}
            endpoint = "https://queue.fal.run/fal-ai/wan-i2v"
            if reference_image and reference_image.is_file():
                b64 = base64.b64encode(reference_image.read_bytes()).decode("ascii")
                mime = "image/png" if reference_image.suffix.lower() == ".png" else "image/jpeg"
                payload["image_url"] = f"data:{mime};base64,{b64}"
            else:
                endpoint = "https://queue.fal.run/fal-ai/wan-t2v"

            sub = httpx.post(endpoint, headers=headers, json=payload, timeout=30.0)
            sub.raise_for_status()
            status_url = sub.json()["status_url"]
            response_url = sub.json()["response_url"]

            for _ in range(60):
                st = httpx.get(status_url, headers=headers, timeout=15.0).json()
                if st.get("status") == "COMPLETED":
                    break
                time.sleep(3)

            res = httpx.get(response_url, headers=headers, timeout=30.0).json()
            video_url = res["video"]["url"]
            video_bytes = httpx.get(video_url, timeout=60.0).content
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(video_bytes)
            return out_path
        except Exception:
            return self.fallback.generate_shot_clip(shot, style, out_path, size, reference_image)
