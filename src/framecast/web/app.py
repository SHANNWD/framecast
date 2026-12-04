"""FastAPI Web Studio backend for FrameCast."""

from __future__ import annotations

import json
import shutil
import threading
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from framecast.audio import build_narration_and_timings
from framecast.blueprints import get_style_blueprint_markdown
from framecast.compositor import compose_video
from framecast.config import get_settings
from framecast.models import (
    AspectRatio,
    ProjectRequest,
    Storyboard,
    StylePack,
    list_style_packs,
)
from framecast.pipeline import generate_shot_asset, run_pipeline
from framecast.sfx import search_openverse_audio
from framecast.style_extractor import extract_style_from_video
from framecast.voices import list_narration_voices

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="FrameCast Studio", version="0.1.0")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

JOBS: Dict[str, Dict[str, Any]] = {}


class ShotUpdatePayload(BaseModel):
    narration: Optional[str] = None
    camera_motion: Optional[str] = None
    overlay_label: Optional[str] = None
    regenerate_clip: bool = False


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    html_file = STATIC_DIR / "index.html"
    return HTMLResponse(html_file.read_text(encoding="utf-8"))


@app.get("/api/styles")
def api_styles() -> Dict[str, Any]:
    cfg = get_settings()
    packs = list_style_packs(cfg.framecast_style_packs_dir)
    return {"styles": [p.model_dump(mode="json") for p in packs.values()]}


@app.get("/api/styles/{slug}/prompt")
def api_style_prompt(slug: str) -> Dict[str, Any]:
    try:
        return {"slug": slug, "prompt_markdown": get_style_blueprint_markdown(slug)}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/voices")
def api_voices() -> Dict[str, Any]:
    return {"voices": [v.model_dump(mode="json") for v in list_narration_voices()]}


@app.get("/api/sfx/search")
def api_sfx_search(q: str, category: str = "sound_effect", limit: int = 8) -> Dict[str, Any]:
    cfg = get_settings()
    return {
        "results": search_openverse_audio(
            query=q,
            category=category,
            limit=limit,
            token=cfg.openverse_access_token,
        )
    }


@app.post("/api/extract-style")
async def api_extract_style(
    reference_video: UploadFile = File(...),
    name: Optional[str] = Form(None),
) -> Dict[str, Any]:
    cfg = get_settings()
    upload_dir = cfg.framecast_output_dir / "_uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    tmp_vid = upload_dir / f"{uuid.uuid4().hex[:8]}_{Path(reference_video.filename or 'ref.mp4').name}"
    with tmp_vid.open("wb") as f:
        shutil.copyfileobj(reference_video.file, f)

    pack = extract_style_from_video(tmp_vid, name=name)
    return {"style_pack": pack.model_dump(mode="json")}


@app.post("/api/jobs")
async def api_create_job(
    idea: str = Form(...),
    style_pack: str = Form("hormozi-punch"),
    aspect_ratio: str = Form("9:16"),
    visual_backend: str = Form("auto"),
    tts_backend: str = Form("edge"),
    tts_voice: str = Form("andrew-creator-warm"),
    sfx_backend: str = Form("auto"),
    auto_bgm: bool = Form(False),
    target_duration: Optional[float] = Form(None),
    hd: bool = Form(False),
    reference_images: List[UploadFile] = File(default=[]),
    reference_video: Optional[UploadFile] = File(default=None),
) -> Dict[str, Any]:
    cfg = get_settings()
    job_id = uuid.uuid4().hex[:8]
    job_dir = cfg.framecast_output_dir / job_id
    uploads_dir = job_dir / "inputs"
    uploads_dir.mkdir(parents=True, exist_ok=True)

    saved_images: List[str] = []
    for idx, img in enumerate(reference_images):
        if not img.filename:
            continue
        dest = uploads_dir / f"ref_{idx}_{Path(img.filename).name}"
        with dest.open("wb") as f:
            shutil.copyfileobj(img.file, f)
        saved_images.append(str(dest))

    saved_video: Optional[str] = None
    if reference_video and reference_video.filename:
        vdest = uploads_dir / f"style_ref_{Path(reference_video.filename).name}"
        with vdest.open("wb") as f:
            shutil.copyfileobj(reference_video.file, f)
        saved_video = str(vdest)

    req = ProjectRequest(
        idea=idea,
        reference_images=saved_images,
        reference_video=saved_video,
        style_pack=style_pack,
        aspect_ratio=AspectRatio(aspect_ratio),
        target_duration=target_duration,
        visual_backend=visual_backend,
        tts_backend=tts_backend,
        tts_voice=tts_voice,
        sfx_backend=sfx_backend,
        auto_bgm=auto_bgm,
        hd=hd,
    )

    JOBS[job_id] = {
        "job_id": job_id,
        "status": "queued",
        "progress": 0,
        "message": "Queued...",
        "request": req.model_dump(mode="json"),
        "error": None,
    }

    def worker() -> None:
        def on_progress(msg: str, pct: int) -> None:
            JOBS[job_id]["status"] = "running"
            JOBS[job_id]["message"] = msg
            JOBS[job_id]["progress"] = pct

        try:
            res = run_pipeline(req, job_id=job_id, on_progress=on_progress, settings=cfg)
            JOBS[job_id]["status"] = "done"
            JOBS[job_id]["progress"] = 100
            JOBS[job_id]["message"] = "Completed"
            JOBS[job_id]["storyboard"] = res.storyboard.model_dump(mode="json")
            JOBS[job_id]["style_pack"] = res.style_pack.model_dump(mode="json")
        except Exception as exc:
            JOBS[job_id]["status"] = "failed"
            JOBS[job_id]["error"] = str(exc)
            JOBS[job_id]["message"] = f"Error: {exc}"

    threading.Thread(target=worker, daemon=True).start()
    return {"job_id": job_id, "status": "queued"}


@app.get("/api/jobs/{job_id}")
def api_get_job(job_id: str) -> Dict[str, Any]:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.get("/api/jobs/{job_id}/video")
def api_get_video(job_id: str) -> FileResponse:
    cfg = get_settings()
    video_path = cfg.framecast_output_dir / job_id / "final_reel.mp4"
    if not video_path.is_file():
        raise HTTPException(status_code=404, detail="Rendered video not found")
    return FileResponse(path=str(video_path), media_type="video/mp4", filename=f"framecast_{job_id}.mp4")


@app.get("/api/jobs/{job_id}/style")
def api_get_job_style(job_id: str) -> FileResponse:
    cfg = get_settings()
    style_path = cfg.framecast_output_dir / job_id / "style_pack.json"
    if not style_path.is_file():
        raise HTTPException(status_code=404, detail="StylePack not found")
    return FileResponse(path=str(style_path), media_type="application/json", filename=f"style_{job_id}.json")


@app.patch("/api/jobs/{job_id}/shots/{shot_index}")
def api_update_shot(job_id: str, shot_index: int, payload: ShotUpdatePayload) -> Dict[str, Any]:
    cfg = get_settings()
    job_dir = cfg.framecast_output_dir / job_id
    sb_path = job_dir / "storyboard.json"
    style_path = job_dir / "style_pack.json"
    if not sb_path.is_file() or not style_path.is_file():
        raise HTTPException(status_code=404, detail="Job artifacts not found")

    storyboard = Storyboard.model_validate_json(sb_path.read_text(encoding="utf-8"))
    style = StylePack.model_validate_json(style_path.read_text(encoding="utf-8"))
    if shot_index < 0 or shot_index >= len(storyboard.shots):
        raise HTTPException(status_code=404, detail="Shot index out of range")

    shot = storyboard.shots[shot_index]
    if payload.narration is not None:
        shot.narration = payload.narration.strip()
    if payload.camera_motion is not None:
        shot.camera_motion = payload.camera_motion  # type: ignore[assignment]
    if payload.overlay_label is not None:
        shot.overlay_label = payload.overlay_label or None

    req_dict = JOBS.get(job_id, {}).get("request", {})
    visual_backend = req_dict.get("visual_backend", "local_motion")
    tts_backend = req_dict.get("tts_backend", "edge")
    tts_voice = req_dict.get("tts_voice", "andrew-creator-warm")
    sfx_backend = req_dict.get("sfx_backend", "auto")
    auto_bgm = bool(req_dict.get("auto_bgm", False))
    hd = bool(req_dict.get("hd", False))

    if payload.regenerate_clip or not shot.clip_path:
        generate_shot_asset(
            shot=shot,
            storyboard=storyboard,
            style=style,
            work_dir=job_dir,
            visual_backend=visual_backend,
            hd=hd,
            settings=cfg,
        )

    storyboard.full_script = " ".join(s.narration for s in storyboard.shots)
    audio_path, words = build_narration_and_timings(
        shots=storyboard.shots,
        work_dir=job_dir,
        tts_backend=tts_backend,
        tts_voice=tts_voice,
        tts_speed=style.audio.tts_speed,
        sfx_on_cuts=style.audio.sfx_on_cuts,
        sfx_backend=sfx_backend,
        auto_bgm=auto_bgm,
        use_whisper=cfg.framecast_use_whisper,
        whisper_model=cfg.framecast_whisper_model,
        settings=cfg,
    )
    sb_path.write_text(json.dumps(storyboard.model_dump(mode="json"), indent=2), encoding="utf-8")

    compose_video(
        shots=storyboard.shots,
        style=style,
        words=words,
        audio_path=audio_path,
        output_path=job_dir / "final_reel.mp4",
        work_dir=job_dir,
        hd=hd,
    )
    if job_id in JOBS:
        JOBS[job_id]["storyboard"] = storyboard.model_dump(mode="json")

    return {"status": "updated", "storyboard": storyboard.model_dump(mode="json")}
