"""Voiceover synthesis, Earshot/Openverse sound design, and word-level caption alignment."""

from __future__ import annotations

import asyncio
import re
import wave
from pathlib import Path
from typing import List, Optional, Tuple

import httpx

from framecast.config import Settings, get_settings
from framecast.ffmpeg_utils import run_ffmpeg
from framecast.models import Shot, WordTiming
from framecast.sfx import fetch_openverse_asset, resolve_cut_sfx
from framecast.voices import humanize_narration_text, resolve_narration_voice


def _combine_rate(speed: float, delta: str) -> str:
    base_pct = round((speed - 1.0) * 100)
    try:
        extra = int(delta.replace("%", "").replace("+", ""))
    except ValueError:
        extra = 0
    total = max(-40, min(60, base_pct + extra))
    return f"{total:+d}%"


async def _edge_tts_to_file(
    text: str,
    voice: str,
    rate: str,
    pitch: str,
    out_path: Path,
) -> None:
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(str(out_path))


def _write_silent_wav(out_path: Path, duration: float, sample_rate: int = 24000) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    n_frames = max(1, int(duration * sample_rate))
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * n_frames)
    return out_path


def synthesize_shot_voiceover(
    text: str,
    out_path: Path,
    backend: str = "edge",
    voice: str = "andrew-creator-warm",
    speed: float = 1.05,
    fallback_duration: float = 2.4,
    settings: Optional[Settings] = None,
) -> Path:
    """Synthesize natural human-cadence spoken audio for a shot."""
    cfg = settings or get_settings()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    clean_text = humanize_narration_text(text)
    if not clean_text or backend == "silent":
        return _write_silent_wav(out_path.with_suffix(".wav"), fallback_duration)

    profile = resolve_narration_voice(voice)

    try:
        if backend == "elevenlabs" and cfg.elevenlabs_api_key:
            vid = cfg.elevenlabs_voice_id or profile.elevenlabs_voice_id
            resp = httpx.post(
                f"https://api.elevenlabs.io/v1/text-to-speech/{vid}",
                headers={"xi-api-key": cfg.elevenlabs_api_key},
                json={
                    "text": clean_text,
                    "model_id": "eleven_multilingual_v2",
                    "voice_settings": {"stability": 0.45, "similarity_boost": 0.80, "style": 0.35},
                },
                timeout=30.0,
            )
            resp.raise_for_status()
            mp3_path = out_path.with_suffix(".mp3")
            mp3_path.write_bytes(resp.content)
            return mp3_path

        if backend == "openai" and cfg.openai_api_key:
            resp = httpx.post(
                "https://api.openai.com/v1/audio/speech",
                headers={"Authorization": f"Bearer {cfg.openai_api_key}"},
                json={
                    "model": "gpt-4o-mini-tts",
                    "voice": profile.openai_voice,
                    "input": clean_text,
                },
                timeout=30.0,
            )
            resp.raise_for_status()
            mp3_path = out_path.with_suffix(".mp3")
            mp3_path.write_bytes(resp.content)
            return mp3_path

        if backend == "edge":
            mp3_path = out_path.with_suffix(".mp3")
            rate = _combine_rate(speed, profile.rate_delta)
            asyncio.run(
                _edge_tts_to_file(
                    clean_text,
                    profile.edge_voice,
                    rate,
                    profile.pitch,
                    mp3_path,
                )
            )
            if mp3_path.exists() and mp3_path.stat().st_size > 0:
                return mp3_path
    except Exception:
        pass

    return _write_silent_wav(out_path.with_suffix(".wav"), fallback_duration)


def get_audio_duration(audio_path: Path) -> float:
    """Measure exact duration of a WAV/MP3 via wave or ffmpeg decoding."""
    if audio_path.suffix.lower() == ".wav":
        with wave.open(str(audio_path), "rb") as wf:
            return wf.getnframes() / float(wf.getframerate() or 24000)

    tmp_wav = audio_path.with_suffix(".probe.wav")
    try:
        run_ffmpeg(["-i", str(audio_path), "-ac", "1", "-ar", "16000", str(tmp_wav)])
        with wave.open(str(tmp_wav), "rb") as wf:
            return wf.getnframes() / float(wf.getframerate() or 16000)
    finally:
        if tmp_wav.exists():
            tmp_wav.unlink()


def _proportional_word_timings(
    text: str,
    start_offset: float,
    duration: float,
) -> List[WordTiming]:
    tokens = [t for t in re.split(r"\s+", text.strip()) if t]
    if not tokens:
        return []
    weights = [max(2.0, float(len(re.sub(r"[^A-Za-z0-9]", "", t)))) for t in tokens]
    total_w = sum(weights)
    usable = max(0.2, duration - 0.08)
    cursor = start_offset + 0.04
    timings: List[WordTiming] = []
    for token, w in zip(tokens, weights):
        span = usable * (w / total_w)
        timings.append(WordTiming(word=token, start=round(cursor, 3), end=round(cursor + span, 3)))
        cursor += span
    return timings


def align_words_for_audio(
    audio_path: Path,
    fallback_text: str,
    start_offset: float,
    duration: float,
    use_whisper: bool = True,
    whisper_model: str = "base",
) -> List[WordTiming]:
    """Get word-level timestamps using faster-whisper if available, else proportional alignment."""
    if use_whisper and audio_path.exists() and audio_path.stat().st_size > 1024:
        try:
            from faster_whisper import WhisperModel  # type: ignore

            model = WhisperModel(whisper_model, device="cpu", compute_type="int8")
            segments, _ = model.transcribe(str(audio_path), word_timestamps=True)
            words: List[WordTiming] = []
            for seg in segments:
                for w in seg.words or []:
                    word_txt = (w.word or "").strip()
                    if word_txt:
                        words.append(
                            WordTiming(
                                word=word_txt,
                                start=round(start_offset + float(w.start), 3),
                                end=round(start_offset + float(w.end), 3),
                            )
                        )
            if words:
                return words
        except Exception:
            pass

    return _proportional_word_timings(fallback_text, start_offset, duration)


def build_narration_and_timings(
    shots: List[Shot],
    work_dir: Path,
    tts_backend: str = "edge",
    tts_voice: str = "andrew-creator-warm",
    tts_speed: float = 1.05,
    sfx_on_cuts: bool = True,
    sfx_backend: str = "auto",
    auto_bgm: bool = False,
    bgm_query: str = "ambient chill electronic beat",
    bgm_path: Optional[Path] = None,
    bgm_ducking_db: float = -14.0,
    use_whisper: bool = True,
    whisper_model: str = "base",
    settings: Optional[Settings] = None,
) -> Tuple[Path, List[WordTiming]]:
    """Synthesize per-shot voiceovers, mix Earshot/Openverse SFX + BGM, and align words."""
    cfg = settings or get_settings()
    audio_dir = work_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    sfx_cache = cfg.framecast_output_dir / "_sfx_cache"

    aligned_wavs: List[Path] = []
    all_words: List[WordTiming] = []
    timeline_cursor = 0.0

    for shot in shots:
        raw_audio = synthesize_shot_voiceover(
            text=shot.narration,
            out_path=audio_dir / f"shot_{shot.index:02d}",
            backend=tts_backend,
            voice=tts_voice,
            speed=tts_speed,
            fallback_duration=shot.duration_seconds,
            settings=cfg,
        )
        spoken_dur = get_audio_duration(raw_audio)
        final_dur = round(max(shot.duration_seconds, spoken_dur + 0.18), 2)
        shot.duration_seconds = final_dur

        padded_wav = audio_dir / f"shot_{shot.index:02d}_padded.wav"
        run_ffmpeg([
            "-i", str(raw_audio),
            "-af", f"apad=whole_dur={final_dur:.3f}",
            "-t", f"{final_dur:.3f}",
            "-ac", "2",
            "-ar", "44100",
            str(padded_wav),
        ])
        aligned_wavs.append(padded_wav)

        words = align_words_for_audio(
            audio_path=raw_audio,
            fallback_text=shot.narration,
            start_offset=timeline_cursor,
            duration=min(final_dur, max(spoken_dur, final_dur * 0.85)),
            use_whisper=use_whisper,
            whisper_model=whisper_model,
        )
        all_words.extend(words)
        timeline_cursor += final_dur

    concat_list = audio_dir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in aligned_wavs),
        encoding="utf-8",
    )
    voice_mix = audio_dir / "voice_track.wav"
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(voice_mix)])

    current_mix = voice_mix

    # Mix Earshot / Openverse / Procedural SFX at shot boundaries
    if sfx_on_cuts and sfx_backend != "none" and len(shots) > 1:
        sfx_kinds = [("whoosh transition", "whoosh"), ("ui pop click", "pop"), ("cinematic sub drop", "sub_drop")]
        cut_offsets_ms: List[int] = []
        acc = 0.0
        for s in shots[:-1]:
            acc += s.duration_seconds
            cut_offsets_ms.append(max(0, int((acc - 0.10) * 1000)))

        inputs = ["-i", str(current_mix)]
        filter_parts: List[str] = []
        mix_labels = ["[0:a]"]
        for idx, offset in enumerate(cut_offsets_ms, start=1):
            prompt, kind = sfx_kinds[(idx - 1) % len(sfx_kinds)]
            sfx_file, _ = resolve_cut_sfx(
                prompt=prompt,
                kind=kind,
                out_path=audio_dir / f"sfx_{idx}.wav",
                cache_dir=sfx_cache,
                sfx_backend=sfx_backend,
                openverse_token=cfg.openverse_access_token,
            )
            inputs.extend(["-i", str(sfx_file)])
            filter_parts.append(f"[{idx}:a]volume=0.55,adelay={offset}|{offset}[sfx{idx}]")
            mix_labels.append(f"[sfx{idx}]")

        sfx_mixed = audio_dir / "voice_sfx.wav"
        filter_complex = (
            ";".join(filter_parts)
            + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:normalize=0[out]"
        )
        run_ffmpeg([*inputs, "-filter_complex", filter_complex, "-map", "[out]", str(sfx_mixed)])
        current_mix = sfx_mixed

    # Resolve optional BGM (user-provided or Openverse API auto-BGM)
    resolved_bgm = bgm_path if (bgm_path and bgm_path.is_file()) else None
    if resolved_bgm is None and auto_bgm:
        resolved_bgm, _ = fetch_openverse_asset(
            query=bgm_query,
            cache_dir=sfx_cache,
            category="music",
            max_duration_sec=timeline_cursor + 2.0,
            token=cfg.openverse_access_token,
        )

    if resolved_bgm is not None and resolved_bgm.is_file():
        bgm_mixed = audio_dir / "final_audio.wav"
        gain = 10 ** (bgm_ducking_db / 20.0)
        run_ffmpeg([
            "-i", str(current_mix),
            "-stream_loop", "-1",
            "-i", str(resolved_bgm),
            "-filter_complex",
            f"[1:a]volume={gain:.4f},atrim=0:{timeline_cursor:.3f}[bgm];"
            f"[0:a][bgm]amix=inputs=2:duration=first:normalize=0[out]",
            "-map", "[out]",
            str(bgm_mixed),
        ])
        current_mix = bgm_mixed

    return current_mix, all_words
