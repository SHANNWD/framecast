"""FFmpeg binary discovery and subprocess helpers."""

from __future__ import annotations

import shutil
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import List, Optional


@lru_cache(maxsize=1)
def get_ffmpeg_exe() -> str:
    """Return a working ffmpeg binary path (system PATH or bundled imageio-ffmpeg)."""
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg
    try:
        import imageio_ffmpeg

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).exists():
            return exe
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(
            "FFmpeg executable not found. Install ffmpeg or imageio-ffmpeg."
        ) from exc
    raise RuntimeError("FFmpeg executable not found.")


def run_ffmpeg(args: List[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    """Execute ffmpeg with clean defaults."""
    cmd = [get_ffmpeg_exe(), "-y", "-hide_banner", "-loglevel", "error", *args]
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def mux_video_and_audio(
    video_path: Path,
    audio_path: Optional[Path],
    output_path: Path,
    duration_seconds: Optional[float] = None,
) -> Path:
    """Encode final H.264 MP4 with optional AAC audio track."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    args: List[str] = ["-i", str(video_path)]
    if audio_path and audio_path.exists():
        args.extend(["-i", str(audio_path)])
        args.extend([
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
        ])
    else:
        args.extend(["-c:v", "copy"])

    if duration_seconds is not None:
        args.extend(["-t", f"{duration_seconds:.3f}"])
    args.extend(["-movflags", "+faststart", str(output_path)])
    run_ffmpeg(args)
    return output_path
