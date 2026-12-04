# Graphic Style Prompt Blueprint: Retro Arcade 80s (`retro-arcade-80s`)

> **Vibe:** Punchy 1980s arcade energy with hard offset drop shadows, cyan/yellow pixel blocks, and whip transitions.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `retro-arcade` (font size `66`, `2` words/line, uppercase=`True`)
- **Color Palette:** Primary `#22D3EE`, Accent `#FACC15`, Contrast `1.18`, Saturation `1.24`, Vignette `0.3`
- **Pacing & Transition:** Avg `1.9s` cuts (`[1.6, 2.0, 1.8, 2.2, 1.9]`), transition=`whip`
- **Remotion Spring Physics:** `damping: 10, stiffness: 230, mass: 0.7 (arcade snap)`

## Backdrop & Graphic Elements
- **Backdrop:** Deep CRT black (#09090E) with retro cyan (#22D3EE) perspective grid and faint scanlines.
- **On-Screen Graphics:** Hard-edged rectangular badges with 6px solid shadow offset, SCORE/LEVEL UP counters, and pixel dividers.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 1.6s): Arcade START banner + snap zoom onto reference subject.
- Scene 2 (Power-Ups, 2.0s): 3 retro power-up stat bars filling up beside subject.
- Scene 3 (Macro Boss Shot, 1.8s): Tight crop with target reticle.
- Scene 4 (High Score, 2.2s): Animated score counter.
- Scene 5 (CTA, 1.9s): PRESS SAVE / FOLLOW arcade prompt.

## Narration & Sound Design
- **Recommended Voices:** `libby-uk-bright, guy-us-casual, william-au-confident` (TTS speed `1.1x`)
- **SFX & BGM Recipe:** Retro pop clicks + fast whip whoosh.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Retro Arcade 80s" (retro-arcade-80s) graphic style.
Use Deep CRT black (#09090E) with retro cyan (#22D3EE) perspective grid and faint scanlines.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 10, stiffness: 230, mass: 0.7 (arcade snap)).
Keep spoken narration conversational at ~2.5 words/sec matched to [1.6, 2.0, 1.8, 2.2, 1.9], voiced by libby-uk-bright.
Add Retro pop clicks + fast whip whoosh. and subject-aware retro-arcade kinetic captions inside Reels safe zones.
```
