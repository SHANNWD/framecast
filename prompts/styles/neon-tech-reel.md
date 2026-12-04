# Graphic Style Prompt Blueprint: Neon Tech Reel (`neon-tech-reel`)

> **Vibe:** Electric AI & developer showcase with glowing cyan/violet halos, whip transitions, and luminous neon-glow captions.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `neon-glow` (font size `64`, `3` words/line, uppercase=`True`)
- **Color Palette:** Primary `#E2E8F0`, Accent `#A855F7`, Contrast `1.16`, Saturation `1.18`, Vignette `0.35`
- **Pacing & Transition:** Avg `2.4s` cuts (`[1.8, 2.4, 2.2, 2.6, 2.4, 2.8]`), transition=`whip`
- **Remotion Spring Physics:** `damping: 12, stiffness: 195, mass: 0.85`

## Backdrop & Graphic Elements
- **Backdrop:** Void black (#07080F) with dual cyan (#22D3EE) and violet (#A855F7) moving mesh orbs and subtle dot-grid.
- **On-Screen Graphics:** Glowing border cards, animated status pills, and neon SVG sweep lines.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 1.8s): Neon rim glow sweeps across reference subject + bold glowing headline.
- Scene 2 (Stack/Specs, 2.4s): Subject framed cleanly beside 3 glowing spec chips staggered in.
- Scene 3 (Macro Tech, 2.2s): Zoomed detail with animated horizontal scan beam.
- Scene 4 (Benchmark, 2.6s): Animated metric ring / count-up counter with neon glow.
- Scene 5 (CTA, 2.4s): Clean repo/product end-card with glowing CTA pill.

## Narration & Sound Design
- **Recommended Voices:** `emma-editorial-soft, prabhat-in-calm, neerja-in-expressive` (TTS speed `1.05x`)
- **SFX & BGM Recipe:** Digital pop + whip whoosh between cuts.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Neon Tech Reel" (neon-tech-reel) graphic style.
Use Void black (#07080F) with dual cyan (#22D3EE) and violet (#A855F7) moving mesh orbs and subtle dot-grid.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 12, stiffness: 195, mass: 0.85).
Keep spoken narration conversational at ~2.5 words/sec matched to [1.8, 2.4, 2.2, 2.6, 2.4, 2.8], voiced by emma-editorial-soft.
Add Digital pop + whip whoosh between cuts. and subject-aware neon-glow kinetic captions inside Reels safe zones.
```
