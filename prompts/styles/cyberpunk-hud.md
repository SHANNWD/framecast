# Graphic Style Prompt Blueprint: Cyberpunk HUD (`cyberpunk-hud`)

> **Vibe:** Futuristic HUD telemetry with glowing cyan (#06B6D4) corner brackets, reticle targets, and whip cuts.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `cyber-hud` (font size `56`, `3` words/line, uppercase=`True`)
- **Color Palette:** Primary `#E0F2FE`, Accent `#06B6D4`, Contrast `1.16`, Saturation `1.15`, Vignette `0.36`
- **Pacing & Transition:** Avg `2.3s` cuts (`[1.9, 2.4, 2.2, 2.6, 2.3]`), transition=`whip`
- **Remotion Spring Physics:** `damping: 13, stiffness: 190, mass: 0.85`

## Backdrop & Graphic Elements
- **Backdrop:** Deep cyber navy (#060B16) with cyan/teal scanlines and subtle radar ring.
- **On-Screen Graphics:** Corner brackets around subject & captions, telemetry readouts, and target lock animations.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 1.9s): Target reticle locks onto reference subject + HUD boot badge.
- Scene 2 (Scan Specs, 2.4s): Telemetry callout lines pointing to 3 subject zones.
- Scene 3 (Macro Scan, 2.2s): Zoomed detail with sweeping cyan scan beam.
- Scene 4 (Output Telemetry, 2.6s): Animated HUD gauge / metric.
- Scene 5 (CTA, 2.3s): Bracketed system-ready CTA.

## Narration & Sound Design
- **Recommended Voices:** `christopher-us-trailer, prabhat-in-calm, neerja-in-expressive` (TTS speed `1.05x`)
- **SFX & BGM Recipe:** Tech shutter + digital riser + whip whoosh.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Cyberpunk HUD" (cyberpunk-hud) graphic style.
Use Deep cyber navy (#060B16) with cyan/teal scanlines and subtle radar ring.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 13, stiffness: 190, mass: 0.85).
Keep spoken narration conversational at ~2.5 words/sec matched to [1.9, 2.4, 2.2, 2.6, 2.3], voiced by christopher-us-trailer.
Add Tech shutter + digital riser + whip whoosh. and subject-aware cyber-hud kinetic captions inside Reels safe zones.
```
