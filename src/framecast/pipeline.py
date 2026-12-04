"""End-to-end FrameCast orchestration pipeline."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from framecast.audio import build_narration_and_timings
from framecast.compositor import compose_video
from framecast.config import Settings, get_settings
from framecast.director import generate_storyboard
from framecast.generators import get_visual_generator
from framecast.generators.remotion_renderer import remotion_is_ready, render_with_remotion
from framecast.models import (
    ProjectRequest,
    Shot,
    Storyboard,
    StylePack,
    load_style_pack,
    save_style_pack,
)
from framecast.style_extractor import extract_style_from_video
from framecast.vision_qa import sample_clip_subject_and_zone, score_reference_consistency


@dataclass
class PipelineResult:
    """Artifacts produced by a full FrameCast render run."""

    job_id: str
    output_video: Path
    storyboard_path: Path
    style_pack_path: Path
    storyboard: Storyboard
    style_pack: StylePack


def resolve_style_pack(
    request: ProjectRequest,
    work_dir: Path,
    settings: Optional[Settings] = None,
) -> StylePack:
    """Load requested StylePack or extract one dynamically from a reference video."""
    cfg = settings or get_settings()
    if request.reference_video:
        ref_vid = Path(request.reference_video)
        style = extract_style_from_video(ref_vid)
        save_style_pack(style, work_dir / "cloned_style.json")
    else:
        style = load_style_pack(request.style_pack, extra_dir=cfg.framecast_style_packs_dir)

    if request.aspect_ratio is not None:
        style = style.model_copy(update={"aspect_ratio": request.aspect_ratio})
    return style


def generate_shot_asset(
    shot: Shot,
    storyboard: Storyboard,
    style: StylePack,
    work_dir: Path,
    visual_backend: str,
    hd: bool = False,
    settings: Optional[Settings] = None,
) -> Shot:
    """Generate or regenerate a single shot clip and update Vision QA metadata."""
    cfg = settings or get_settings()
    generator = get_visual_generator(visual_backend, cfg)
    size = style.aspect_ratio.dimensions(hd=hd)

    ref_img: Optional[Path] = None
    if (
        shot.reference_image_index is not None
        and 0 <= shot.reference_image_index < len(storyboard.reference_images)
    ):
        candidate = Path(storyboard.reference_images[shot.reference_image_index])
        if candidate.is_file():
            ref_img = candidate

    clip_path = work_dir / "clips" / f"shot_{shot.index:02d}.mp4"
    generator.generate_shot_clip(
        shot=shot,
        style=style,
        out_path=clip_path,
        size=size,
        reference_image=ref_img,
    )
    shot.clip_path = str(clip_path)

    subject_box, zone = sample_clip_subject_and_zone(clip_path)
    shot.subject_box = subject_box
    shot.caption_zone = zone
    if ref_img is not None:
        shot.qa_score = score_reference_consistency(clip_path, ref_img)

    return shot


def run_pipeline(
    request: ProjectRequest,
    output_path: Optional[Path] = None,
    job_id: Optional[str] = None,
    on_progress: Optional[Callable[[str, int], None]] = None,
    settings: Optional[Settings] = None,
) -> PipelineResult:
    """Execute the full dual-input (Idea + Ref Image + Style/Ref Video) pipeline."""
    cfg = settings or get_settings()
    jid = job_id or uuid.uuid4().hex[:8]
    job_dir = cfg.framecast_output_dir / jid
    job_dir.mkdir(parents=True, exist_ok=True)

    def notify(msg: str, pct: int) -> None:
        if on_progress:
            on_progress(msg, pct)

    notify("Resolving style pack...", 10)
    style = resolve_style_pack(request, job_dir, cfg)
    style_path = save_style_pack(style, job_dir / "style_pack.json")

    notify("Directing multi-shot storyboard...", 25)
    storyboard = generate_storyboard(
        idea=request.idea,
        style=style,
        reference_images=request.reference_images,
        target_duration=request.target_duration,
        settings=cfg,
    )

    notify("Synthesizing voiceover, SFX & word timings...", 45)
    bgm = Path(request.bgm_path) if request.bgm_path else None
    audio_path, word_timings = build_narration_and_timings(
        shots=storyboard.shots,
        work_dir=job_dir,
        tts_backend=request.tts_backend,
        tts_voice=request.tts_voice,
        tts_speed=style.audio.tts_speed,
        sfx_on_cuts=style.audio.sfx_on_cuts,
        sfx_backend=request.sfx_backend,
        auto_bgm=request.auto_bgm,
        bgm_path=bgm,
        bgm_ducking_db=style.audio.bgm_ducking_db,
        use_whisper=cfg.framecast_use_whisper,
        whisper_model=cfg.framecast_whisper_model,
        settings=cfg,
    )

    storyboard_path = job_dir / "storyboard.json"
    final_mp4 = output_path or (job_dir / "final_reel.mp4")

    use_remotion = (
        request.visual_backend == "remotion"
        or (request.visual_backend == "auto" and remotion_is_ready())
    )

    if use_remotion:
        # Run Vision QA directly on each reference image (fast) and let Remotion compose all scenes
        import cv2

        from framecast.vision_qa import choose_caption_zone, detect_subject_box

        for shot in storyboard.shots:
            if (
                shot.reference_image_index is not None
                and 0 <= shot.reference_image_index < len(storyboard.reference_images)
            ):
                ref_p = Path(storyboard.reference_images[shot.reference_image_index])
                if ref_p.is_file():
                    img = cv2.imread(str(ref_p))
                    if img is not None:
                        box = detect_subject_box(img)
                        shot.subject_box = box
                        shot.caption_zone = choose_caption_zone(box)
                        shot.qa_score = 1.0

        storyboard_path.write_text(
            json.dumps(storyboard.model_dump(mode="json"), indent=2),
            encoding="utf-8",
        )
        notify("Rendering multi-scene motion graphics with Remotion...", 75)
        render_with_remotion(
            storyboard=storyboard,
            style=style,
            words=word_timings,
            audio_path=audio_path,
            output_path=final_mp4,
            job_id=jid,
            hd=request.hd,
            safe_zone_hud=request.safe_zone_hud,
        )
    else:
        total_shots = max(1, len(storyboard.shots))
        for i, shot in enumerate(storyboard.shots):
            pct = 55 + int(25 * (i / total_shots))
            notify(f"Rendering shot {i + 1}/{total_shots} + Vision QA...", pct)
            generate_shot_asset(
                shot=shot,
                storyboard=storyboard,
                style=style,
                work_dir=job_dir,
                visual_backend=request.visual_backend,
                hd=request.hd,
                settings=cfg,
            )

        storyboard_path.write_text(
            json.dumps(storyboard.model_dump(mode="json"), indent=2),
            encoding="utf-8",
        )

        notify("Compositing final video & kinetic captions...", 88)
        compose_video(
            shots=storyboard.shots,
            style=style,
            words=word_timings,
            audio_path=audio_path,
            output_path=final_mp4,
            work_dir=job_dir,
            hd=request.hd,
            safe_zone_hud=request.safe_zone_hud,
        )

    notify("Done!", 100)
    return PipelineResult(
        job_id=jid,
        output_video=final_mp4,
        storyboard_path=storyboard_path,
        style_pack_path=style_path,
        storyboard=storyboard,
        style_pack=style,
    )
