"""MCP server exposing FrameCast video creation & style cloning tools."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

from framecast.config import get_settings
from framecast.director import generate_storyboard
from framecast.models import AspectRatio, ProjectRequest, list_style_packs, save_style_pack
from framecast.pipeline import run_pipeline
from framecast.style_extractor import extract_style_from_video


def main() -> None:
    """Run FrameCast MCP server over stdio."""
    try:
        from mcp.server.fastmcp import FastMCP  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "MCP support requires the optional 'mcp' extra: pip install 'framecast[mcp]'"
        ) from exc

    mcp = FastMCP("framecast")

    @mcp.tool()
    def get_style_packs() -> str:
        """List all available FrameCast StylePacks as JSON."""
        cfg = get_settings()
        packs = list_style_packs(cfg.framecast_style_packs_dir)
        return json.dumps({k: v.model_dump(mode="json") for k, v in packs.items()}, indent=2)

    @mcp.tool()
    def clone_style_from_video(video_path: str, output_json: str, name: Optional[str] = None) -> str:
        """Extract a portable StylePack JSON (cut rhythm, color grade, captions) from a reference video."""
        pack = extract_style_from_video(Path(video_path), name=name)
        saved = save_style_pack(pack, Path(output_json))
        return json.dumps({"saved_to": str(saved), "style_pack": pack.model_dump(mode="json")}, indent=2)

    @mcp.tool()
    def plan_storyboard(
        idea: str,
        style_pack: str = "hormozi-punch",
        reference_images: Optional[List[str]] = None,
        target_duration: Optional[float] = None,
    ) -> str:
        """Generate a multi-shot storyboard aligned to a StylePack and reference images."""
        from framecast.models import load_style_pack

        cfg = get_settings()
        style = load_style_pack(style_pack, extra_dir=cfg.framecast_style_packs_dir)
        sb = generate_storyboard(
            idea=idea,
            style=style,
            reference_images=reference_images or [],
            target_duration=target_duration,
            settings=cfg,
        )
        return json.dumps(sb.model_dump(mode="json"), indent=2)

    @mcp.tool()
    def create_reel(
        idea: str,
        reference_images: Optional[List[str]] = None,
        reference_video: Optional[str] = None,
        style_pack: str = "hormozi-punch",
        aspect_ratio: str = "9:16",
        visual_backend: str = "local_motion",
        tts_backend: str = "edge",
        output_path: Optional[str] = None,
    ) -> str:
        """Render a complete captioned video from an idea, reference image(s), and style or reference video."""
        req = ProjectRequest(
            idea=idea,
            reference_images=reference_images or [],
            reference_video=reference_video,
            style_pack=style_pack,
            aspect_ratio=AspectRatio(aspect_ratio),
            visual_backend=visual_backend,
            tts_backend=tts_backend,
        )
        res = run_pipeline(req, output_path=Path(output_path) if output_path else None)
        return json.dumps(
            {
                "job_id": res.job_id,
                "output_video": str(res.output_video),
                "storyboard_path": str(res.storyboard_path),
                "style_pack": res.style_pack.slug,
                "shots": len(res.storyboard.shots),
            },
            indent=2,
        )

    mcp.run()


if __name__ == "__main__":
    main()
