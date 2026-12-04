"""Tests for offline Director, Vision QA placement, and kinetic caption overlay."""

import numpy as np

from framecast.blueprints import STYLE_SPECS, get_style_blueprint_markdown
from framecast.captions import group_words_into_phrases, render_caption_overlay
from framecast.config import Settings
from framecast.director import generate_storyboard
from framecast.models import CaptionConfig, SubjectBox, WordTiming, load_style_pack
from framecast.sfx import synthesize_procedural_sfx
from framecast.vision_qa import choose_caption_zone
from framecast.voices import humanize_narration_text, list_narration_voices, resolve_narration_voice


def test_director_offline_storyboard_with_refs() -> None:
    style = load_style_pack("ugc-product-fast")
    cfg = Settings(framecast_director_provider="offline")
    sb = generate_storyboard(
        idea="Minimalist matte black smart espresso machine",
        style=style,
        reference_images=["a.png", "b.png"],
        target_duration=8.0,
        settings=cfg,
    )
    assert len(sb.shots) >= 3
    assert sb.shots[0].role == "hook"
    assert sb.shots[0].scene_type == "hero_reveal"
    assert sb.shots[-1].role == "cta"
    assert sb.shots[-1].scene_type == "cta_end"
    assert len({s.scene_type for s in sb.shots}) >= 3
    assert sb.shots[0].reference_image_index == 0
    assert sb.shots[1].reference_image_index == 1


def test_all_20_style_blueprints_exist() -> None:
    assert len(STYLE_SPECS) == 20
    for slug in STYLE_SPECS:
        md = get_style_blueprint_markdown(slug)
        assert "Multi-Scene Choreography Prompt" in md
        assert "Copy-Paste LLM Prompt Template" in md


def test_vision_qa_avoids_bottom_subject() -> None:
    bottom_subject = SubjectBox(x=0.2, y=0.60, w=0.6, h=0.25, label="product")
    zone = choose_caption_zone(bottom_subject)
    assert zone in {"top", "middle"}


def test_render_caption_overlay_changes_pixels() -> None:
    style = load_style_pack("hormozi-punch")
    frame = np.zeros((640, 360, 3), dtype=np.uint8)
    words = [
        WordTiming(word="STOP", start=0.0, end=0.5),
        WordTiming(word="SCROLLING", start=0.5, end=1.0),
    ]
    phrases = group_words_into_phrases(words, words_per_line=2)
    out = render_caption_overlay(
        frame,
        t_sec=0.25,
        phrases=phrases,
        cfg=style.captions,
        zone="bottom",
        badge_text="HOOK",
        safe_zone_hud=True,
    )
    assert out.shape == frame.shape
    assert int(out.sum()) > 0


def test_all_15_graphic_caption_presets_render() -> None:
    frame = np.zeros((320, 180, 3), dtype=np.uint8)
    words = [
        WordTiming(word="FAST", start=0.0, end=0.4),
        WordTiming(word="BUILD", start=0.4, end=0.8),
    ]
    phrases = group_words_into_phrases(words, words_per_line=2)
    presets = [
        "hormozi-pop",
        "karaoke-pill",
        "neon-glow",
        "minimal-serif",
        "boxed-highlight",
        "glass-card",
        "gradient-wave",
        "retro-arcade",
        "typewriter-mono",
        "split-bicolor",
        "comic-burst",
        "editorial-quote",
        "cyber-hud",
        "cinematic-letterbox",
        "chalk-sketch",
    ]
    for preset in presets:
        cfg = CaptionConfig(preset=preset)  # type: ignore[arg-type]
        out = render_caption_overlay(frame, t_sec=0.2, phrases=phrases, cfg=cfg)
        assert out.shape == frame.shape
        assert int(out.sum()) > 0


def test_20_narration_voices_and_sfx(tmp_path) -> None:
    voices = list_narration_voices()
    assert len(voices) == 20
    assert len({v.id for v in voices}) == 20
    resolved = resolve_narration_voice("ava-natural-storyteller")
    assert resolved.edge_voice == "en-US-AvaMultilingualNeural"
    assert "..." in humanize_narration_text("Stop scrolling — watch this")

    for kind in ("whoosh", "pop", "sub_drop", "riser", "shutter"):
        wav = synthesize_procedural_sfx(kind, tmp_path / f"{kind}.wav")
        assert wav.is_file() and wav.stat().st_size > 1000
