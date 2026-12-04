"""Director agent: turns an Idea + Reference Images + StylePack into a Storyboard."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional

import httpx

from framecast.config import Settings, get_settings
from framecast.models import Shot, Storyboard, StylePack

SYSTEM_PROMPT = """You are FrameCast Director, an elite short-form video director.
Given a user's IDEA, optional REFERENCE IMAGES, and a target STYLE PACK (cut rhythm and tone),
write a tight, high-retention multi-shot storyboard.

Rules:
- Return ONLY valid JSON matching:
  {
    "title": "Short catchy title",
    "shots": [
      {
        "role": "hook" | "body" | "proof" | "cta",
        "narration": "Spoken words for this shot (concise, natural, matched to shot duration)",
        "visual_prompt": "Visual description preserving consistency with the reference image",
        "camera_motion": "push_in" | "pull_out" | "pan_left" | "pan_right" | "ken_burns",
        "overlay_label": "Optional 2-4 word HUD badge or null"
      }
    ]
  }
- Shot 1 MUST be a scroll-stopping hook (<= 10 words spoken).
- Final shot MUST be a crisp CTA or payoff.
- Keep spoken words proportional to each shot's duration (~2.5 words per second).
"""


def _target_shot_durations(style: StylePack, target_duration: Optional[float]) -> List[float]:
    base = list(style.pacing.shot_durations) or [style.pacing.avg_shot_seconds] * 4
    if target_duration is None:
        return base[:6] if len(base) >= 3 else (base * 2)[:4]

    durations: List[float] = []
    total = 0.0
    idx = 0
    while total < target_duration - 0.6 and len(durations) < 12:
        d = base[idx % len(base)]
        remaining = target_duration - total
        if remaining < style.pacing.min_shot_seconds and durations:
            durations[-1] = round(durations[-1] + remaining, 2)
            break
        d = min(d, max(style.pacing.min_shot_seconds, remaining))
        durations.append(round(d, 2))
        total += d
        idx += 1
    return durations or [round(target_duration, 2)]


def _extract_json_block(text: str) -> Dict[str, Any]:
    cleaned = text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        brace_match = re.search(r"(\{.*\})", cleaned, flags=re.DOTALL)
        if brace_match:
            cleaned = brace_match.group(1)
    return json.loads(cleaned)


def _call_anthropic(prompt: str, settings: Settings) -> Optional[Dict[str, Any]]:
    if not settings.anthropic_api_key:
        return None
    model = settings.framecast_director_model or "claude-sonnet-4-5"
    resp = httpx.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": settings.anthropic_api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": model,
            "max_tokens": 1400,
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=45.0,
    )
    resp.raise_for_status()
    data = resp.json()
    text = "".join(block.get("text", "") for block in data.get("content", []))
    return _extract_json_block(text)


def _call_openai(prompt: str, settings: Settings) -> Optional[Dict[str, Any]]:
    if not settings.openai_api_key and not settings.openai_base_url:
        return None
    base_url = (settings.openai_base_url or "https://api.openai.com/v1").rstrip("/")
    model = settings.framecast_director_model or "gpt-4o-mini"
    headers = {"Content-Type": "application/json"}
    if settings.openai_api_key:
        headers["Authorization"] = f"Bearer {settings.openai_api_key}"
    resp = httpx.post(
        f"{base_url}/chat/completions",
        headers=headers,
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.7,
        },
        timeout=45.0,
    )
    resp.raise_for_status()
    text = resp.json()["choices"][0]["message"]["content"]
    return _extract_json_block(text)


def _call_gemini(prompt: str, settings: Settings) -> Optional[Dict[str, Any]]:
    if not settings.gemini_api_key:
        return None
    model = settings.framecast_director_model or "gemini-2.5-flash"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    resp = httpx.post(
        url,
        params={"key": settings.gemini_api_key},
        json={
            "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        },
        timeout=45.0,
    )
    resp.raise_for_status()
    candidates = resp.json().get("candidates", [])
    text = candidates[0]["content"]["parts"][0]["text"]
    return _extract_json_block(text)


def _offline_storyboard(
    idea: str,
    durations: List[float],
    ref_count: int,
    style: StylePack,
) -> Dict[str, Any]:
    """Deterministic, punchy storyboard builder when no LLM key is configured."""
    clean_idea = idea.strip().rstrip(".")
    words = clean_idea.split()
    topic_short = " ".join(words[:7]) if len(words) > 7 else clean_idea

    motions = ["push_in", "pan_right", "ken_burns", "pan_left", "pull_out"]
    templates = [
        ("hook", f"Stop scrolling — look at {topic_short}.", f"Dramatic hero opening shot of {clean_idea}, crisp lighting, keeping exact reference subject identity.", "HOOK"),
        ("body", f"Most people miss why {topic_short} changes everything.", f"Close-up detail reveal of {clean_idea}, dynamic {style.name} color grade.", "THE DETAIL"),
        ("proof", "Built with precision from the very first frame.", f"Side-angle studio motion shot highlighting texture and craft of {clean_idea}.", "CRAFT"),
        ("body", "Every cut matches the rhythm so your audience stays locked in.", f"Smooth sweeping movement around {clean_idea}, dramatic depth of field.", "FLOW"),
        ("cta", f"Drop a comment if you want to try {topic_short} next.", f"Bold wide payoff hero frame of {clean_idea}, clean negative space for CTA.", "TRY IT"),
    ]

    shots: List[Dict[str, Any]] = []
    for i, dur in enumerate(durations):
        if i == 0:
            role, narr, vprompt, label = templates[0]
        elif i == len(durations) - 1:
            role, narr, vprompt, label = templates[-1]
        else:
            role, narr, vprompt, label = templates[1 + ((i - 1) % 3)]

        # Trim narration slightly if the shot is very short
        max_words = max(4, int(round(dur * 2.8)))
        narr_words = narr.split()
        if len(narr_words) > max_words:
            narr = " ".join(narr_words[:max_words]).rstrip(",;-") + "."

        shots.append({
            "role": role,
            "narration": narr,
            "visual_prompt": vprompt,
            "camera_motion": motions[i % len(motions)],
            "overlay_label": label,
            "reference_image_index": (i % ref_count) if ref_count > 0 else None,
        })

    return {
        "title": topic_short.title(),
        "shots": shots,
    }


def generate_storyboard(
    idea: str,
    style: StylePack,
    reference_images: Optional[List[str]] = None,
    target_duration: Optional[float] = None,
    settings: Optional[Settings] = None,
) -> Storyboard:
    """Create a multi-shot Storyboard aligned with the StylePack pacing."""
    cfg = settings or get_settings()
    refs = list(reference_images or [])
    durations = _target_shot_durations(style, target_duration)

    user_prompt = (
        f"IDEA: {idea}\n"
        f"STYLE PACK: {style.name} ({style.description})\n"
        f"REFERENCE IMAGES PROVIDED: {len(refs)}\n"
        f"REQUIRED SHOT COUNT: {len(durations)}\n"
        f"SHOT DURATIONS (seconds): {durations}\n"
        "Ensure visual_prompt preserves the subject/style of the reference image(s)."
    )

    raw: Optional[Dict[str, Any]] = None
    provider = cfg.framecast_director_provider.lower()
    callers = {
        "anthropic": _call_anthropic,
        "gemini": _call_gemini,
        "openai": _call_openai,
    }

    order = (
        [provider]
        if provider in callers
        else ["anthropic", "gemini", "openai"]
    )
    for name in order:
        if provider == "offline":
            break
        try:
            raw = callers[name](user_prompt, cfg)
            if raw and raw.get("shots"):
                break
        except Exception:
            raw = None

    if not raw or not raw.get("shots"):
        raw = _offline_storyboard(idea, durations, len(refs), style)

    raw_shots = raw["shots"][: len(durations)]
    while len(raw_shots) < len(durations):
        raw_shots.append(raw_shots[-1])

    shots: List[Shot] = []
    for idx, dur in enumerate(durations):
        item = raw_shots[idx]
        role = item.get("role", "body")
        if role not in {"hook", "body", "proof", "cta"}:
            role = "hook" if idx == 0 else ("cta" if idx == len(durations) - 1 else "body")
        motion = item.get("camera_motion", "push_in")
        if motion not in {"push_in", "pull_out", "pan_left", "pan_right", "ken_burns", "static"}:
            motion = "push_in"
        ref_idx = item.get("reference_image_index")
        if refs and (ref_idx is None or not isinstance(ref_idx, int)):
            ref_idx = idx % len(refs)
        elif not refs:
            ref_idx = None

        shots.append(
            Shot(
                index=idx,
                role=role,
                duration_seconds=dur,
                narration=str(item.get("narration", "")).strip() or idea,
                visual_prompt=str(item.get("visual_prompt", "")).strip() or idea,
                camera_motion=motion,
                reference_image_index=ref_idx,
                overlay_label=item.get("overlay_label"),
            )
        )

    full_script = " ".join(s.narration for s in shots).strip()
    return Storyboard(
        title=str(raw.get("title") or idea[:48]).strip(),
        idea=idea,
        style_slug=style.slug,
        full_script=full_script,
        shots=shots,
        reference_images=refs,
    )
