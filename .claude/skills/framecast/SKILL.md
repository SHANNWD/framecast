---
name: framecast
description: Code-driven Remotion (.tsx/.js) + Python Audio/SFX video director skill. Use whenever creating, directing, coding, or rendering short-form or product videos from an idea, reference image(s), or reference video style.
---

# FrameCast Agentic Video Director Skill

FrameCast transforms an **idea**, **reference image(s)**, and **graphic style (or cloned reference video)** into broadcast-grade motion-graphics videos by pairing **LLM-authored Remotion (`.tsx`/`.js`) compositions** with **natural human TTS**, **Earshot/Openverse SFX**, and **subject-aware kinetic captions**.

## Mandatory Workflow (When Connected to an LLM)

1. **Inspect Inputs & Style Blueprint**
   - If a reference video is provided, run `framecast extract-style <video>` (or MCP `clone_style_from_video`) to extract cut durations, color grade, and caption preset.
   - Read the exact graphic prompt script in `prompts/styles/<style-slug>.md` (or call MCP `get_style_blueprint`). Every one of the 20 graphic styles has strict typography, layout, backdrop, camera spring, and transition instructions.
2. **Write Natural Human Narration (20 Voice Profiles)**
   - Read `references/narration-and-sfx-guide.md`.
   - Select one of the 20 human narration profiles (`framecast voices` / MCP `get_narration_voices`).
   - Write conversational, punchy, spoken-word copy (short sentences, contractions, rhythmic beats, ~2.3–2.7 words/sec). Never write stiff brochure copy.
3. **Design Multi-Scene Visual Choreography (Never Repeat 1 Static Image)**
   - Even with **only 1 reference image**, design **4–6 visually distinct scenes** across the video:
     1. **Scene 1 — Hook / Hero Reveal:** Full-bleed or glowing 3D-tilted product/subject entrance with animated mesh backdrop, floating rim light, and bold 2–4 word hook headline.
     2. **Scene 2 — Feature Callout Split:** Reference image framed smoothly on one side (or upper half) while 2–3 staggered glass/accent feature badges animate in with SVG connector lines.
     3. **Scene 3 — Macro / Detail Crop:** Tight zoomed-in detail crop highlighting texture/craft, overlaid with a subtle telemetry/spec tag or animated underline.
     4. **Scene 4 — Metric / Proof Card:** Animated count-up number or comparison card (e.g. `9 BAR`, `30 SEC`, `100% LOCAL`) paired with subtle parallax background.
     5. **Scene 5 — Payoff / CTA End-Card:** Clean wide hero lockup + pulsing CTA pill + safe-zone-aligned end frame.
4. **Author or Parameterize Remotion Code (`remotion/`)**
   - Read `references/remotion-motion-rules.md` before writing or editing `.tsx` files.
   - Either:
     - Edit/extend `remotion/src/FrameCastReel.tsx` or create a custom composition in `remotion/src/compositions/` registered in `remotion/src/Root.tsx`, OR
     - Generate structured `inputProps` JSON (`scenes[]`, `callouts[]`, `metricValue`, `headline`, `wordTimings[]`, `styleSlug`) and render with `npx remotion render` / `framecast create --backend remotion`.
5. **Generate Audio, Word Timings & SFX**
   - Synthesize per-shot natural TTS (`edge-tts`, OpenAI, or ElevenLabs), extract word-level timestamps (`faster-whisper` or calibrated alignment), add cut SFX via **Earshot / Openverse API / procedural synth**, and duck commercial-safe Openverse BGM under speech.
6. **Render & Audit**
   - Render via `npx remotion render` inside `remotion/` (or `framecast create --backend remotion`).
   - Verify output dimensions, audio sync, and Instagram Reels safe-zone clearance (top 12%, bottom 21%, right-edge icons).

## Reference Files (Load as Needed)
- `references/remotion-motion-rules.md` — Deterministic React/Remotion animation & physics guardrails.
- `references/narration-and-sfx-guide.md` — Human-like script formulas, voice selection, and Earshot/Openverse SFX cues.
- `references/graphic-style-prompts.md` — Master index of all 20 graphic styles and when to use each.
