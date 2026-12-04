"""Remotion CLI renderer backend for FrameCast code-driven motion graphics."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional

from framecast.models import Storyboard, StylePack, WordTiming


def get_remotion_dir() -> Optional[Path]:
    """Locate the bundled Remotion workspace directory."""
    candidates = [
        Path("remotion"),
        Path(__file__).resolve().parents[3] / "remotion",
    ]
    for path in candidates:
        if (path / "package.json").is_file() and (path / "src" / "Root.tsx").is_file():
            return path.resolve()
    return None


def remotion_is_ready() -> bool:
    """Return True when npx and remotion/node_modules are ready to render."""
    rdir = get_remotion_dir()
    if rdir is None or shutil.which("npx") is None:
        return False
    return (rdir / "node_modules" / "@remotion").exists()


def render_with_remotion(
    storyboard: Storyboard,
    style: StylePack,
    words: List[WordTiming],
    audio_path: Optional[Path],
    output_path: Path,
    job_id: str,
    hd: bool = False,
    safe_zone_hud: bool = False,
) -> Path:
    """Prepare props + static assets and invoke `npx remotion render FrameCastReel`."""
    remotion_dir = get_remotion_dir()
    if remotion_dir is None:
        raise RuntimeError("Remotion directory not found in repository.")
    if not (remotion_dir / "node_modules").exists():
        raise RuntimeError("Remotion dependencies not installed. Run `npm install` in remotion/.")

    assets_rel = Path("assets") / job_id
    assets_dir = remotion_dir / "public" / assets_rel
    assets_dir.mkdir(parents=True, exist_ok=True)

    # Copy reference images into remotion/public/assets/<job_id>/
    image_map: dict[int, str] = {}
    for idx, img_str in enumerate(storyboard.reference_images):
        src = Path(img_str)
        if src.is_file():
            dest_name = f"ref_{idx}{src.suffix.lower() or '.jpg'}"
            shutil.copy2(src, assets_dir / dest_name)
            image_map[idx] = (assets_rel / dest_name).as_posix()

    audio_rel: Optional[str] = None
    if audio_path and audio_path.is_file():
        audio_name = f"mix{audio_path.suffix.lower() or '.wav'}"
        shutil.copy2(audio_path, assets_dir / audio_name)
        audio_rel = (assets_rel / audio_name).as_posix()

    w, h = style.aspect_ratio.dimensions(hd=hd)
    props_payload = {
        "title": storyboard.title,
        "idea": storyboard.idea,
        "style": {
            "name": style.name,
            "slug": style.slug,
            "fps": style.fps,
            "width": w,
            "height": h,
            "transition": style.pacing.transition,
            "accent_hex": style.color_grade.accent_hex,
            "primary_color": style.captions.primary_color,
            "bg_color": style.captions.bg_color,
            "caption_preset": style.captions.preset,
            "words_per_line": style.captions.words_per_line,
            "uppercase": style.captions.uppercase,
            "vignette": style.color_grade.vignette,
        },
        "shots": [
            {
                "index": s.index,
                "role": s.role,
                "scene_type": s.scene_type,
                "duration_seconds": s.duration_seconds,
                "narration": s.narration,
                "headline": s.headline,
                "subtext": s.subtext,
                "callouts": s.callouts,
                "metric_value": s.metric_value,
                "metric_label": s.metric_label,
                "camera_motion": s.camera_motion,
                "overlay_label": s.overlay_label,
                "caption_zone": s.caption_zone if style.captions.subject_aware else "bottom",
                "image_asset": image_map.get(s.reference_image_index)
                if s.reference_image_index is not None
                else None,
            }
            for s in storyboard.shots
        ],
        "words": [wt.model_dump(mode="json") for wt in words],
        "audio_asset": audio_rel,
        "safe_zone_hud": safe_zone_hud,
    }

    props_file = assets_dir / "props.json"
    props_file.write_text(json.dumps(props_payload, indent=2), encoding="utf-8")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    npx_exe = shutil.which("npx.cmd") or shutil.which("npx") or "npx"
    cmd = [
        npx_exe,
        "remotion",
        "render",
        "src/index.ts",
        "FrameCastReel",
        str(output_path.resolve()),
        f"--props={props_file.resolve()}",
        "--log=error",
    ]
    res = subprocess.run(cmd, cwd=str(remotion_dir), capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Remotion render failed: {res.stderr or res.stdout}")
    return output_path
