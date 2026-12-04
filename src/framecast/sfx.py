"""SFX & Music Engine: Earshot local synthesis, Openverse CC API, and procedural fallback."""

from __future__ import annotations

import hashlib
import math
import shutil
import struct
import subprocess
import wave
from pathlib import Path
from typing import Dict, List, Optional

import httpx
from pydantic import BaseModel

from framecast.ffmpeg_utils import run_ffmpeg

OPENVERSE_AUDIO_URL = "https://api.openverse.org/v1/audio/"


class AudioAssetAttribution(BaseModel):
    """Attribution record for fetched Creative Commons audio from Openverse."""

    title: str
    creator: str = "Unknown"
    license: str = "cc0"
    source: str = "openverse"
    url: str = ""
    attribution: str = ""


def _write_wav(samples: List[float], out_path: Path, sample_rate: int = 24000) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    buf = bytearray()
    for s in samples:
        clamped = max(-1.0, min(1.0, s))
        buf.extend(struct.pack("<h", int(clamped * 32767)))
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(buf))
    return out_path


def synthesize_procedural_sfx(
    kind: str,
    out_path: Path,
    duration: float = 0.22,
    sample_rate: int = 24000,
) -> Path:
    """Generate clean procedural SFX (whoosh, pop, riser, sub_drop, shutter)."""
    n_frames = max(1, int(duration * sample_rate))
    samples: List[float] = []

    if kind == "pop":
        for i in range(n_frames):
            t = i / sample_rate
            env = math.exp(-t * 28.0)
            freq = 520.0 * math.exp(-t * 14.0) + 120.0
            samples.append(math.sin(2.0 * math.pi * freq * t) * env * 0.35)
    elif kind == "sub_drop":
        for i in range(n_frames):
            t = i / sample_rate
            env = math.exp(-t * 6.5)
            freq = 140.0 * math.exp(-t * 3.8) + 42.0
            samples.append(math.sin(2.0 * math.pi * freq * t) * env * 0.42)
    elif kind == "riser":
        for i in range(n_frames):
            t = i / sample_rate
            p = i / max(1, n_frames - 1)
            env = (p ** 1.5) * 0.28
            freq = 180.0 + 720.0 * (p ** 2)
            samples.append(math.sin(2.0 * math.pi * freq * t) * env)
    elif kind == "shutter":
        for i in range(n_frames):
            t = i / sample_rate
            click1 = math.exp(-((t - 0.02) * 140.0) ** 2)
            click2 = math.exp(-((t - 0.09) * 140.0) ** 2) * 0.7
            tone = math.sin(2.0 * math.pi * 1100.0 * t)
            samples.append((click1 + click2) * tone * 0.32)
    else:  # whoosh
        for i in range(n_frames):
            t = i / sample_rate
            p = i / max(1, n_frames - 1)
            env = math.sin(math.pi * p) ** 1.6
            freq = 150.0 + 360.0 * p
            samples.append(math.sin(2.0 * math.pi * freq * t) * env * 0.24)

    return _write_wav(samples, out_path.with_suffix(".wav"), sample_rate=sample_rate)


def _try_earshot_sfx(prompt: str, out_path: Path) -> Optional[Path]:
    """Use installed `earshot` CLI or Python package to generate local CPU SFX."""
    wav_target = out_path.with_suffix(".wav")
    wav_target.parent.mkdir(parents=True, exist_ok=True)
    exe = shutil.which("earshot")
    if exe:
        try:
            subprocess.run(
                [exe, "make", prompt, "-o", str(wav_target)],
                capture_output=True,
                text=True,
                timeout=20,
                check=True,
            )
            if wav_target.is_file() and wav_target.stat().st_size > 200:
                return wav_target
        except Exception:
            pass
    return None


def search_openverse_audio(
    query: str,
    category: Optional[str] = "sound_effect",
    license_type: str = "commercial",
    limit: int = 5,
    token: Optional[str] = None,
) -> List[Dict[str, str]]:
    """Query the public Openverse API for openly licensed SFX or BGM tracks."""
    headers = {"Accept": "application/json", "User-Agent": "FrameCast/0.1"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    params: Dict[str, object] = {
        "q": query,
        "license_type": license_type,
        "page_size": max(1, min(20, limit)),
    }
    if category == "music":
        params["category"] = "music"
    elif category == "sound_effect":
        params["source"] = "freesound"

    resp = httpx.get(OPENVERSE_AUDIO_URL, params=params, headers=headers, timeout=12.0)
    resp.raise_for_status()
    results = resp.json().get("results", [])

    # Retry without source/category constraint if filtered search returned 0 items
    if not results and ("category" in params or "source" in params):
        params.pop("category", None)
        params.pop("source", None)
        resp = httpx.get(OPENVERSE_AUDIO_URL, params=params, headers=headers, timeout=12.0)
        resp.raise_for_status()
        results = resp.json().get("results", [])

    cleaned: List[Dict[str, str]] = []
    for item in results:
        audio_url = item.get("url") or item.get("fileUrl") or ""
        if not audio_url:
            continue
        cleaned.append(
            {
                "id": str(item.get("id", "")),
                "title": str(item.get("title", "Untitled")),
                "creator": str(item.get("creator", "Unknown")),
                "license": str(item.get("license", "cc0")),
                "source": str(item.get("source", "openverse")),
                "url": str(audio_url),
                "attribution": str(item.get("attribution", "")),
            }
        )
    return cleaned


def fetch_openverse_asset(
    query: str,
    cache_dir: Path,
    category: str = "sound_effect",
    max_duration_sec: Optional[float] = 2.0,
    token: Optional[str] = None,
) -> tuple[Optional[Path], Optional[AudioAssetAttribution]]:
    """Search Openverse, download the top asset into cache_dir, and normalize to WAV."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    slug_hash = hashlib.md5(f"{category}:{query}".encode()).hexdigest()[:10]
    cached_wav = cache_dir / f"openverse_{category}_{slug_hash}.wav"
    if cached_wav.is_file() and cached_wav.stat().st_size > 1000:
        return cached_wav, AudioAssetAttribution(title=query, source="openverse-cache")

    try:
        items = search_openverse_audio(query=query, category=category, limit=5, token=token)
        for item in items:
            raw_dl = cache_dir / f"raw_{slug_hash}"
            audio_resp = httpx.get(item["url"], follow_redirects=True, timeout=15.0)
            if audio_resp.status_code != 200 or len(audio_resp.content) < 512:
                continue
            raw_dl.write_bytes(audio_resp.content)
            ff_args = ["-i", str(raw_dl), "-ac", "2", "-ar", "44100"]
            if max_duration_sec is not None:
                ff_args.extend(["-t", f"{max_duration_sec:.2f}"])
            ff_args.append(str(cached_wav))
            run_ffmpeg(ff_args)
            if raw_dl.exists():
                raw_dl.unlink()
            if cached_wav.is_file() and cached_wav.stat().st_size > 512:
                attr = AudioAssetAttribution(
                    title=item["title"],
                    creator=item["creator"],
                    license=item["license"],
                    source=item["source"],
                    url=item["url"],
                    attribution=item["attribution"],
                )
                return cached_wav, attr
    except Exception:
        return None, None
    return None, None


def resolve_cut_sfx(
    prompt: str,
    kind: str,
    out_path: Path,
    cache_dir: Path,
    sfx_backend: str = "auto",
    openverse_token: Optional[str] = None,
) -> tuple[Path, Optional[AudioAssetAttribution]]:
    """Resolve an SFX clip using Earshot -> Openverse API -> Procedural synthesis."""
    backend = sfx_backend.lower().strip()

    if backend in {"auto", "earshot"}:
        earshot_path = _try_earshot_sfx(prompt, out_path)
        if earshot_path is not None:
            return earshot_path, AudioAssetAttribution(title=prompt, source="earshot")

    if backend in {"auto", "openverse"}:
        ov_path, attr = fetch_openverse_asset(
            query=prompt,
            cache_dir=cache_dir,
            category="sound_effect",
            max_duration_sec=0.65,
            token=openverse_token,
        )
        if ov_path is not None:
            return ov_path, attr

    return synthesize_procedural_sfx(kind=kind, out_path=out_path), None
