# Graphic Style Prompt Blueprint: UGC Product Fast (`ugc-product-fast`)

> **Vibe:** High-converting daytime UGC commercial built around product reference photos, crisp emerald accents, and boxed word highlights.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `boxed-highlight` (font size `62`, `3` words/line, uppercase=`False`)
- **Color Palette:** Primary `#FFFFFF`, Accent `#22C55E`, Contrast `1.06`, Saturation `1.12`, Vignette `0.12`
- **Pacing & Transition:** Avg `2.0s` cuts (`[1.5, 2.0, 1.8, 2.2, 2.0, 2.5]`), transition=`cut`
- **Remotion Spring Physics:** `damping: 13, stiffness: 185, mass: 0.8 (crisp modern bounce)`

## Backdrop & Graphic Elements
- **Backdrop:** Clean dark studio slate (#111827) with fresh emerald (#22C55E) rim accent and subtle specular sweep.
- **On-Screen Graphics:** Verified checkmark pills, 3-item benefit checklist sliding in sequentially, and fast product spec tags.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 1.5s): Instant hero snap with floating rating pill and problem/solution hook.
- Scene 2 (Benefits, 2.0s): Product framed top-center while 3 crisp benefit badges stagger below at frames 3, 8, 13.
- Scene 3 (Detail Zoom, 1.8s): Tight crop onto the core mechanism with pulsing emerald hotspot ring.
- Scene 4 (Speed Metric, 2.2s): Big bold proof number + checkmarks.
- Scene 5 (CTA, 2.5s): Product hero + Save/Shop CTA card inside Reels safe zone.

## Narration & Sound Design
- **Recommended Voices:** `ava-natural-storyteller, andrew-creator-warm, natasha-au-friendly` (TTS speed `1.1x`)
- **SFX & BGM Recipe:** pop SFX on each benefit badge entrance + fast whoosh on cuts.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "UGC Product Fast" (ugc-product-fast) graphic style.
Use Clean dark studio slate (#111827) with fresh emerald (#22C55E) rim accent and subtle specular sweep.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 13, stiffness: 185, mass: 0.8 (crisp modern bounce)).
Keep spoken narration conversational at ~2.5 words/sec matched to [1.5, 2.0, 1.8, 2.2, 2.0, 2.5], voiced by ava-natural-storyteller.
Add pop SFX on each benefit badge entrance + fast whoosh on cuts. and subject-aware boxed-highlight kinetic captions inside Reels safe zones.
```
