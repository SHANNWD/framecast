# Graphic Style Prompt Blueprint: Tokyo Night Drift (`tokyo-night-drift`)

> **Vibe:** High-contrast cyber-night magenta (#EC4899) & cyan aesthetic with luminous glow titles and whip transitions.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `neon-glow` (font size `64`, `3` words/line, uppercase=`True`)
- **Color Palette:** Primary `#F1F5F9`, Accent `#EC4899`, Contrast `1.2`, Saturation `1.26`, Vignette `0.38`
- **Pacing & Transition:** Avg `2.0s` cuts (`[1.7, 2.0, 1.9, 2.2, 2.0]`), transition=`whip`
- **Remotion Spring Physics:** `damping: 12, stiffness: 205, mass: 0.8`

## Backdrop & Graphic Elements
- **Backdrop:** Deep night indigo (#070710) with neon magenta/cyan bokeh glow.
- **On-Screen Graphics:** Neon geometric accents, glowing borders, and kinetic speed overlays.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 1.7s): Neon magenta flash + rapid hero reveal.
- Scene 2 (Night Specs, 2.0s): Whip-in neon spec cards.
- Scene 3 (Macro Reflection, 1.9s): Tight detail crop with neon rim sweep.
- Scene 4 (Speed Stat, 2.2s): Glowing counter card.
- Scene 5 (CTA, 2.0s): Electric night CTA.

## Narration & Sound Design
- **Recommended Voices:** `aria-us-dynamic, ryan-uk-cinematic, ava-natural-storyteller` (TTS speed `1.08x`)
- **SFX & BGM Recipe:** Riser + fast whip whoosh + sub_drop.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Tokyo Night Drift" (tokyo-night-drift) graphic style.
Use Deep night indigo (#070710) with neon magenta/cyan bokeh glow.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 12, stiffness: 205, mass: 0.8).
Keep spoken narration conversational at ~2.5 words/sec matched to [1.7, 2.0, 1.9, 2.2, 2.0], voiced by aria-us-dynamic.
Add Riser + fast whip whoosh + sub_drop. and subject-aware neon-glow kinetic captions inside Reels safe zones.
```
