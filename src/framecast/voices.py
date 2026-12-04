"""20 curated natural human-like narration voice profiles for FrameCast."""

from __future__ import annotations

import re
from typing import Dict, List

from pydantic import BaseModel


class NarrationVoice(BaseModel):
    """Metadata and multi-provider mapping for a natural human narration voice."""

    id: str
    name: str
    gender: str
    accent: str
    tone: str
    edge_voice: str
    openai_voice: str
    elevenlabs_voice_id: str
    rate_delta: str = "+0%"
    pitch: str = "+0Hz"
    recommended_for: str = ""


NARRATION_VOICES: List[NarrationVoice] = [
    NarrationVoice(
        id="andrew-creator-warm",
        name="Andrew — Warm Creator (US)",
        gender="Male",
        accent="US",
        tone="Warm & Conversational",
        edge_voice="en-US-AndrewMultilingualNeural",
        openai_voice="ash",
        elevenlabs_voice_id="pNInz6obpgDQGcFmaJgB",
        rate_delta="+2%",
        pitch="+0Hz",
        recommended_for="Product launches, founder stories, daily Reels",
    ),
    NarrationVoice(
        id="ava-natural-storyteller",
        name="Ava — Natural Storyteller (US)",
        gender="Female",
        accent="US",
        tone="Expressive & Relatable",
        edge_voice="en-US-AvaMultilingualNeural",
        openai_voice="coral",
        elevenlabs_voice_id="EXAVITQu4vr4xnSDxMaL",
        rate_delta="+2%",
        pitch="+0Hz",
        recommended_for="Lifestyle, creator tips, UGC hooks",
    ),
    NarrationVoice(
        id="brian-documentary",
        name="Brian — Deep Documentary (US)",
        gender="Male",
        accent="US",
        tone="Calm & Authoritative",
        edge_voice="en-US-BrianMultilingualNeural",
        openai_voice="onyx",
        elevenlabs_voice_id="VR6AewLTigWG4xSOukaG",
        rate_delta="-3%",
        pitch="-2Hz",
        recommended_for="Mini-documentaries, tech explainers, essays",
    ),
    NarrationVoice(
        id="emma-editorial-soft",
        name="Emma — Polished Editorial (US)",
        gender="Female",
        accent="US",
        tone="Crisp & Modern",
        edge_voice="en-US-EmmaMultilingualNeural",
        openai_voice="nova",
        elevenlabs_voice_id="21m00Tcm4TlvDq8ikWAM",
        rate_delta="+0%",
        pitch="+0Hz",
        recommended_for="Design breakdowns, luxury & SaaS demos",
    ),
    NarrationVoice(
        id="ryan-uk-cinematic",
        name="Ryan — British Cinematic (UK)",
        gender="Male",
        accent="UK",
        tone="Smooth & Refined",
        edge_voice="en-GB-RyanNeural",
        openai_voice="fable",
        elevenlabs_voice_id="onwK4e9ZLuTAKqWW03F9",
        rate_delta="-2%",
        pitch="-1Hz",
        recommended_for="Luxury products, automotive, storytelling",
    ),
    NarrationVoice(
        id="sonia-uk-luxury",
        name="Sonia — British Luxury (UK)",
        gender="Female",
        accent="UK",
        tone="Poised & Warm",
        edge_voice="en-GB-SoniaNeural",
        openai_voice="shimmer",
        elevenlabs_voice_id="Xb7hH8MSUJpSbSDYk0k2",
        rate_delta="-2%",
        pitch="+0Hz",
        recommended_for="Fashion, skincare, minimal editorial Reels",
    ),
    NarrationVoice(
        id="libby-uk-bright",
        name="Libby — Upbeat London (UK)",
        gender="Female",
        accent="UK",
        tone="Friendly & Energetic",
        edge_voice="en-GB-LibbyNeural",
        openai_voice="coral",
        elevenlabs_voice_id="jsCqWAovK2LkecY7zXl4",
        rate_delta="+4%",
        pitch="+1Hz",
        recommended_for="Fast-paced travel, hacks, lifestyle shorts",
    ),
    NarrationVoice(
        id="thomas-uk-podcast",
        name="Thomas — Fireside Podcast (UK)",
        gender="Male",
        accent="UK",
        tone="Thoughtful & Grounded",
        edge_voice="en-GB-ThomasNeural",
        openai_voice="echo",
        elevenlabs_voice_id="TX3LPaxmHKxFdv7VOQHJ",
        rate_delta="-3%",
        pitch="-2Hz",
        recommended_for="Podcast clips, philosophy, business insights",
    ),
    NarrationVoice(
        id="william-au-confident",
        name="William — Confident Narrator (AU)",
        gender="Male",
        accent="AU",
        tone="Clear & Energetic",
        edge_voice="en-AU-WilliamMultilingualNeural",
        openai_voice="ash",
        elevenlabs_voice_id="IKne3meq5aSn9XLyUdCD",
        rate_delta="+3%",
        pitch="+0Hz",
        recommended_for="Startup demos, fitness, outdoors",
    ),
    NarrationVoice(
        id="natasha-au-friendly",
        name="Natasha — Sunny Conversational (AU)",
        gender="Female",
        accent="AU",
        tone="Bright & Approachable",
        edge_voice="en-AU-NatashaNeural",
        openai_voice="sage",
        elevenlabs_voice_id="AZnzlk1XvdvUeBnXmlld",
        rate_delta="+2%",
        pitch="+0Hz",
        recommended_for="Wellness, coffee/food products, vlogs",
    ),
    NarrationVoice(
        id="neerja-in-expressive",
        name="Neerja — Expressive Story (IN)",
        gender="Female",
        accent="IN",
        tone="Expressive & Engaging",
        edge_voice="en-IN-NeerjaExpressiveNeural",
        openai_voice="nova",
        elevenlabs_voice_id="MF3mGyEYCl7XYWbV9V6O",
        rate_delta="+1%",
        pitch="+0Hz",
        recommended_for="Tech tutorials, creator stories, product reviews",
    ),
    NarrationVoice(
        id="prabhat-in-calm",
        name="Prabhat — Calm Tech Host (IN)",
        gender="Male",
        accent="IN",
        tone="Steady & Informative",
        edge_voice="en-IN-PrabhatNeural",
        openai_voice="echo",
        elevenlabs_voice_id="ErXwobaYiN019PkySvjV",
        rate_delta="+0%",
        pitch="+0Hz",
        recommended_for="Coding demos, AI breakdowns, explainers",
    ),
    NarrationVoice(
        id="liam-ca-direct",
        name="Liam — Punchy Direct (CA)",
        gender="Male",
        accent="CA",
        tone="Crisp & Motivational",
        edge_voice="en-CA-LiamNeural",
        openai_voice="onyx",
        elevenlabs_voice_id="ErXwobaYiN019PkySvjV",
        rate_delta="+5%",
        pitch="+0Hz",
        recommended_for="Hormozi-style hooks, finance, productivity",
    ),
    NarrationVoice(
        id="clara-ca-warm",
        name="Clara — Intimate Studio (CA)",
        gender="Female",
        accent="CA",
        tone="Soft & Sincere",
        edge_voice="en-CA-ClaraNeural",
        openai_voice="ballad",
        elevenlabs_voice_id="21m00Tcm4TlvDq8ikWAM",
        rate_delta="-2%",
        pitch="+0Hz",
        recommended_for="Mindfulness, brand manifestos, testimonials",
    ),
    NarrationVoice(
        id="aria-us-dynamic",
        name="Aria — Dynamic Presenter (US)",
        gender="Female",
        accent="US",
        tone="Vibrant & Persuasive",
        edge_voice="en-US-AriaNeural",
        openai_voice="coral",
        elevenlabs_voice_id="EXAVITQu4vr4xnSDxMaL",
        rate_delta="+4%",
        pitch="+1Hz",
        recommended_for="UGC ads, launch trailers, SaaS highlights",
    ),
    NarrationVoice(
        id="guy-us-casual",
        name="Guy — Casual Friend (US)",
        gender="Male",
        accent="US",
        tone="Relaxed & Authentic",
        edge_voice="en-US-GuyNeural",
        openai_voice="alloy",
        elevenlabs_voice_id="TxGEqnHWrfWFTfGW9XjX",
        rate_delta="+1%",
        pitch="+0Hz",
        recommended_for="Day-in-the-life, indie dev logs, reactions",
    ),
    NarrationVoice(
        id="jenny-us-clear",
        name="Jenny — Clear Studio Guide (US)",
        gender="Female",
        accent="US",
        tone="Balanced & Trustworthy",
        edge_voice="en-US-JennyNeural",
        openai_voice="sage",
        elevenlabs_voice_id="ThT5KcBeYPX3keUQqHPh",
        rate_delta="+0%",
        pitch="+0Hz",
        recommended_for="How-to guides, product walk-throughs",
    ),
    NarrationVoice(
        id="christopher-us-trailer",
        name="Christopher — Bold Trailer (US)",
        gender="Male",
        accent="US",
        tone="Deep & Dramatic",
        edge_voice="en-US-ChristopherNeural",
        openai_voice="onyx",
        elevenlabs_voice_id="VR6AewLTigWG4xSOukaG",
        rate_delta="-4%",
        pitch="-3Hz",
        recommended_for="Cinematic trailers, sports, hype intros",
    ),
    NarrationVoice(
        id="connor-ie-story",
        name="Connor — Irish Storyteller (IE)",
        gender="Male",
        accent="IE",
        tone="Charismatic & Lyrical",
        edge_voice="en-IE-ConnorNeural",
        openai_voice="fable",
        elevenlabs_voice_id="onwK4e9ZLuTAKqWW03F9",
        rate_delta="-1%",
        pitch="+0Hz",
        recommended_for="Travel, craft brands, heritage stories",
    ),
    NarrationVoice(
        id="molly-nz-fresh",
        name="Molly — Fresh & Natural (NZ)",
        gender="Female",
        accent="NZ",
        tone="Light & Genuine",
        edge_voice="en-NZ-MollyNeural",
        openai_voice="shimmer",
        elevenlabs_voice_id="AZnzlk1XvdvUeBnXmlld",
        rate_delta="+2%",
        pitch="+0Hz",
        recommended_for="Eco brands, coffee, creator diaries",
    ),
]

VOICE_INDEX: Dict[str, NarrationVoice] = {v.id: v for v in NARRATION_VOICES}


def list_narration_voices() -> List[NarrationVoice]:
    """Return all 20 curated natural human narration voice profiles."""
    return list(NARRATION_VOICES)


def resolve_narration_voice(voice_id_or_name: str) -> NarrationVoice:
    """Resolve a curated voice profile ID, or wrap a raw Edge voice name safely."""
    if voice_id_or_name in VOICE_INDEX:
        return VOICE_INDEX[voice_id_or_name]
    for v in NARRATION_VOICES:
        if v.edge_voice.lower() == voice_id_or_name.lower():
            return v
    return NarrationVoice(
        id=voice_id_or_name,
        name=voice_id_or_name,
        gender="Custom",
        accent="Custom",
        tone="Natural",
        edge_voice=voice_id_or_name if "-" in voice_id_or_name else "en-US-AndrewMultilingualNeural",
        openai_voice="ash",
        elevenlabs_voice_id="pNInz6obpgDQGcFmaJgB",
    )


def humanize_narration_text(text: str) -> str:
    """Shape punctuation subtly so neural TTS breathes naturally like human speech."""
    cleaned = re.sub(r"\s+", " ", text.strip())
    # Give em-dashes and ellipses natural micro-pauses
    cleaned = cleaned.replace(" — ", ", ... ")
    cleaned = cleaned.replace(" - ", ", ")
    return cleaned
