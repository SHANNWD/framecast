"""End-to-end integration test: Idea + Ref Image + Cloned Ref Video -> Rendered MP4."""

from pathlib import Path

import cv2
import numpy as np
from fastapi.testclient import TestClient

from framecast.config import Settings
from framecast.models import AspectRatio, ProjectRequest
from framecast.pipeline import run_pipeline
from framecast.web.app import app


def _write_ref_image(path: Path) -> Path:
    img = np.zeros((480, 480, 3), dtype=np.uint8)
    img[:, :] = (24, 28, 40)
    cv2.circle(img, (240, 220), 110, (40, 180, 250), -1)
    cv2.imwrite(str(path), img)
    return path


def _write_ref_video(path: Path) -> Path:
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(path), fourcc, 12, (180, 320))
    for color in [(20, 20, 180), (180, 180, 20)]:
        frm = np.full((320, 180, 3), color, dtype=np.uint8)
        for _ in range(16):
            writer.write(frm)
    writer.release()
    return path


def test_e2e_dual_input_pipeline(tmp_path: Path) -> None:
    ref_img = _write_ref_image(tmp_path / "product.png")
    ref_vid = _write_ref_video(tmp_path / "viral_ref.mp4")

    cfg = Settings(
        framecast_director_provider="offline",
        framecast_use_whisper=False,
        framecast_output_dir=tmp_path / "outputs",
    )
    req = ProjectRequest(
        idea="Sleek solar desk lamp built for night owls",
        reference_images=[str(ref_img)],
        reference_video=str(ref_vid),
        aspect_ratio=AspectRatio.PORTRAIT,
        target_duration=5.5,
        visual_backend="local_motion",
        tts_backend="silent",
        sfx_backend="procedural",
        hd=False,
    )
    result = run_pipeline(req, job_id="testjob", settings=cfg)
    assert result.output_video.is_file()
    assert result.output_video.stat().st_size > 10_000
    assert result.storyboard_path.is_file()
    assert result.style_pack_path.is_file()
    assert all(s.clip_path and Path(s.clip_path).is_file() for s in result.storyboard.shots)


def test_web_studio_routes() -> None:
    client = TestClient(app)
    r_index = client.get("/")
    assert r_index.status_code == 200
    assert "FrameCast" in r_index.text

    r_styles = client.get("/api/styles")
    assert r_styles.status_code == 200
    assert len(r_styles.json()["styles"]) >= 20

    r_prompt = client.get("/api/styles/glassmorphism-saas/prompt")
    assert r_prompt.status_code == 200
    assert "Glassmorphism SaaS" in r_prompt.json()["prompt_markdown"]

    r_voices = client.get("/api/voices")
    assert r_voices.status_code == 200
    assert len(r_voices.json()["voices"]) == 20
