"""Director agent: turns an Idea + Reference Images + Graphic Style Blueprint into a Storyboard."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional

import httpx

from framecast.blueprints import get_style_blueprint_markdown
from framecast.config import Settings, get_settings
from framecast.models import Shot, Storyboard, StylePack

SYSTEM_PROMPT = """You are FrameCast Director, an elite Remotion motion-graphics video director & scriptwriter.
Given a user's IDEA, optional REFERENCE IMAGES, and the full GRAPHIC STYLE PROMPT BLUEPRINT,
write a tight, high-retention multi-scene storyboard with natural, conversational human narration.

Rules:
- Return ONLY valid JSON matching:
  {
    "title": "Short catchy title",
    "shots": [
      {
        "role": "hook" | "body" | "proof" | "cta",
        "scene_type": "hero_reveal" | "feature_callout" | "detail_zoom" | "metric_proof" | "editorial_quote" | "cta_end",
        "narration": "Natural spoken words (~2.4 words/sec, contractions, conversational tone)",
        "headline": "2-5 word punchy on-screen graphic title",
        "subtext": "Optional short subtitle or CTA line",
        "callouts": ["Feature 1", "Feature 2", "Feature 3"],
        "metric_value": "Optional bold stat like 9 BAR or 30s, else null",
        "metric_label": "Optional stat label like EXTRACTION, else null",
        "visual_prompt": "Visual direction preserving consistency with the reference image",
        "camera_motion": "push_in" | "pull_out" | "pan_left" | "pan_right" | "ken_burns",
        "overlay_label": "2-4 word HUD badge or null"
      }
    ]
  }
- NEVER repeat the same scene_type back-to-back. Vary layouts across hero_reveal, feature_callout, detail_zoom, metric_proof, editorial_quote, and cta_end.
- Shot 1 MUST be a scroll-stopping spoken hook (<= 9 words) with scene_type="hero_reveal".
- Final shot MUST be a crisp payoff with scene_type="cta_end".
- Write spoken narration for the ear: natural contractions, no stiff marketing buzzwords.
"""

SCENE_SEQUENCE = [
    "hero_reveal",
    "feature_callout",
    "detail_zoom",
    "metric_proof",
    "editorial_quote",
    "cta_end",
]


def _target_shot_durations(style: StylePack, target_duration: Optional[float]) -> List[float]:
    base = list(style.pacing.shot_durations) or [style.pacing.avg_shot_seconds] * 4
    if target_duration is None:
        return base[:5] if len(base) >= 4 else (base * 2)[:5]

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
            "max_tokens": 1800,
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


def _extract_idea_highlights(idea: str) -> tuple[str, List[str], str]:
    """Derive a punchy short subject, 3 callout phrases, and an optional metric from the idea."""
    clean = re.sub(r"^\d+[- ]?(second|sec|s)\s+", "", idea.strip(), flags=re.IGNORECASE)
    words = clean.rstrip(".").split()
    subject = " ".join(words[:6]) if len(words) > 6 else clean

    # Extract meaningful noun chunks / comma phrases or fall back to smart descriptive tags
    parts = [p.strip(" .") for p in re.split(r"[,;]|\bwith\b|\bfor\b", clean, flags=re.IGNORECASE) if p.strip()]
    callouts = [p[:34].title() for p in parts[1:4] if len(p) > 3]
    defaults = ["Precision Craft", "Studio Finish", "Zero Compromises"]
    while len(callouts) < 3:
        callouts.append(defaults[len(callouts)])

    metric_match = re.search(r"(\d+\s*(?:bar|sec|s|x|%|k|min|hrs?))", idea, flags=re.IGNORECASE)
    metric_val = metric_match.group(1).upper() if metric_match else "30 SEC"
    return subject, callouts[:3], metric_val


def _offline_storyboard(
    idea: str,
    durations: List[float],
    ref_count: int,
    style: StylePack,
) -> Dict[str, Any]:
    """Build a varied multi-scene storyboard with natural spoken cadence when no LLM key is set."""
    subject, callouts, metric_val = _extract_idea_highlights(idea)
    motions = ["push_in", "pan_right", "ken_burns", "pan_left", "pull_out"]

    scene_blueprints = [
        {
            "role": "hook",
            "scene_type": "hero_reveal",
            "narration": f"Wait — take a closer look at {subject}.",
            "headline": subject.title(),
            "subtext": f"{style.name} Edition",
            "callouts": [],
            "metric_value": None,
            "metric_label": None,
            "label": "THE REVEAL",
        },
        {
            "role": "body",
            "scene_type": "feature_callout",
            "narration": f"Here's what actually makes {subject} stand out.",
            "headline": "Built Different",
            "subtext": "",
            "callouts": callouts,
            "metric_value": None,
            "metric_label": None,
            "label": "KEY DETAILS",
        },
        {
            "role": "proof",
            "scene_type": "detail_zoom",
            "narration": "Every angle and surface detail is dialed in cleanly.",
            "headline": "Up Close & Crisp",
            "subtext": callouts[0],
            "callouts": [],
            "metric_value": None,
            "metric_label": None,
            "label": "MACRO",
        },
        {
            "role": "body",
            "scene_type": "metric_proof",
            "narration": f"And it delivers real results in {metric_val.lower()} flat.",
            "headline": "Zero Guesswork",
            "subtext": "",
            "callouts": [],
            "metric_value": metric_val,
            "metric_label": "PERFORMANCE",
            "label": "THE PROOF",
        },
        {
            "role": "cta",
            "scene_type": "cta_end",
            "narration": "Save this setup so you can try it next.",
            "headline": "Save This Setup",
            "subtext": "Built with FrameCast",
            "callouts": [],
            "metric_value": None,
            "metric_label": None,
            "label": "NEXT STEP",
        },
    ]

    shots: List[Dict[str, Any]] = []
    for i, dur in enumerate(durations):
        if i == 0:
            tpl = dict(scene_blueprints[0])
        elif i == len(durations) - 1:
            tpl = dict(scene_blueprints[-1])
        else:
            tpl = dict(scene_blueprints[1 + ((i - 1) % 3)])

        max_words = max(5, int(round(dur * 2.8)))
        narr_words = str(tpl["narration"]).split()
        if len(narr_words) > max_words:
            tpl["narration"] = " ".join(narr_words[:max_words]).rstrip(",;-") + "."

        shots.append({
            "role": tpl["role"],
            "scene_type": tpl["scene_type"],
            "narration": tpl["narration"],
            "headline": tpl["headline"],
            "subtext": tpl["subtext"],
            "callouts": tpl["callouts"],
            "metric_value": tpl["metric_value"],
            "metric_label": tpl["metric_label"],
            "visual_prompt": f"{tpl['scene_type']} of {idea} in {style.name} style.",
            "camera_motion": motions[i % len(motions)],
            "overlay_label": tpl["label"],
            "reference_image_index": (i % ref_count) if ref_count > 0 else None,
        })

    return {
        "title": subject.title(),
        "shots": shots,
    }


def generate_storyboard(
    idea: str,
    style: StylePack,
    reference_images: Optional[List[str]] = None,
    target_duration: Optional[float] = None,
    settings: Optional[Settings] = None,
) -> Storyboard:
    """Create a multi-scene Storyboard aligned with the StylePack and its prompt blueprint."""
    cfg = settings or get_settings()
    refs = list(reference_images or [])
    durations = _target_shot_durations(style, target_duration)

    try:
        blueprint_md = get_style_blueprint_markdown(style.slug)
    except FileNotFoundError:
        blueprint_md = f"Style: {style.name} ({style.description})"

    user_prompt = (
        f"IDEA: {idea}\n"
        f"REFERENCE IMAGES PROVIDED: {len(refs)}\n"
        f"REQUIRED SHOT COUNT: {len(durations)}\n"
        f"SHOT DURATIONS (seconds): {durations}\n\n"
        f"--- GRAPHIC STYLE PROMPT BLUEPRINT ---\n{blueprint_md}\n"
    )

    raw: Optional[Dict[str, Any]] = None
    provider = cfg.framecast_director_provider.lower()
    callers = {
        "anthropic": _call_anthropic,
        "gemini": _call_gemini,
        "openai": _call_openai,
    }

    order = [provider] if provider in callers else ["anthropic", "gemini", "openai"]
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

    valid_scenes = set(SCENE_SEQUENCE)
    shots: List[Shot] = []
    for idx, dur in enumerate(durations):
        item = raw_shots[idx]
        role = item.get("role", "body")
        if role not in {"hook", "body", "proof", "cta"}:
            role = "hook" if idx == 0 else ("cta" if idx == len(durations) - 1 else "body")

        scene_type = item.get("scene_type", SCENE_SEQUENCE[idx % len(SCENE_SEQUENCE)])
        if scene_type not in valid_scenes:
            scene_type = "hero_reveal" if idx == 0 else ("cta_end" if idx == len(durations) - 1 else "feature_callout")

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
                scene_type=scene_type,
                duration_seconds=dur,
                narration=str(item.get("narration", "")).strip() or idea,
                headline=str(item.get("headline", "")).strip() or idea[:36],
                subtext=str(item.get("subtext", "")).strip(),
                callouts=[str(c) for c in (item.get("callouts") or [])][:3],
                metric_value=item.get("metric_value"),
                metric_label=item.get("metric_label"),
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
