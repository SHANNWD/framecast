# Graphic Style Prompt Blueprint: Dev Terminal Mono (`dev-terminal-mono`)

> **Vibe:** Clean developer/hacker aesthetic with monospace terminal windows, blinking cursor caret, and emerald (#4ADE80) accents.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `typewriter-mono` (font size `54`, `3` words/line, uppercase=`False`)
- **Color Palette:** Primary `#E2E8F0`, Accent `#4ADE80`, Contrast `1.12`, Saturation `0.98`, Vignette `0.26`
- **Pacing & Transition:** Avg `2.5s` cuts (`[2.0, 2.6, 2.4, 2.8, 2.5]`), transition=`cut`
- **Remotion Spring Physics:** `damping: 16, stiffness: 180, mass: 0.85`

## Backdrop & Graphic Elements
- **Backdrop:** Dark IDE slate (#090D16) with subtle syntax-colored glow and faint monospace grid.
- **On-Screen Graphics:** Terminal chrome bars, `$ command` typing overlays, green status badges, and JSON/spec chips.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 2.0s): Terminal command header typing in above reference hero.
- Scene 2 (Specs as Code, 2.6s): Reference subject beside a dark code/spec card showing 3 key properties.
- Scene 3 (Inspect Zoom, 2.4s): Detail zoom with bounding-box telemetry tag.
- Scene 4 (Benchmark, 2.8s): Terminal output bar showing speed/performance metric.
- Scene 5 (CTA, 2.5s): Repo/install command CTA card.

## Narration & Sound Design
- **Recommended Voices:** `prabhat-in-calm, guy-us-casual, emma-editorial-soft` (TTS speed `1.04x`)
- **SFX & BGM Recipe:** Crisp mechanical key/UI pop + clean cut transitions.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Dev Terminal Mono" (dev-terminal-mono) graphic style.
Use Dark IDE slate (#090D16) with subtle syntax-colored glow and faint monospace grid.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 16, stiffness: 180, mass: 0.85).
Keep spoken narration conversational at ~2.5 words/sec matched to [2.0, 2.6, 2.4, 2.8, 2.5], voiced by prabhat-in-calm.
Add Crisp mechanical key/UI pop + clean cut transitions. and subject-aware typewriter-mono kinetic captions inside Reels safe zones.
```
