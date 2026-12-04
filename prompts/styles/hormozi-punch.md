# Graphic Style Prompt Blueprint: Hormozi Punch (`hormozi-punch`)

> **Vibe:** High-energy creator hook with rapid 2.2s zoom punches, stark black/amber contrast, and oversized 2-word uppercase pop captions.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `hormozi-pop` (font size `74`, `2` words/line, uppercase=`True`)
- **Color Palette:** Primary `#FFFFFF`, Accent `#FFD60A`, Contrast `1.12`, Saturation `1.15`, Vignette `0.28`
- **Pacing & Transition:** Avg `2.2s` cuts (`[1.8, 2.2, 2.0, 2.4, 2.0, 2.6]`), transition=`zoom_punch`
- **Remotion Spring Physics:** `damping: 11, stiffness: 210, mass: 0.75 (snappy overshoot)`

## Backdrop & Graphic Elements
- **Backdrop:** Deep obsidian (#090B10) with high-energy amber (#FFD60A) radial rim glow behind the reference subject.
- **On-Screen Graphics:** Thick rounded pill badges, bold directional SVG arrows pointing to key product details, and kinetic count-up stat badges.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 1.8s): Fast zoom_punch entrance (scale 1.18 -> 1.0) on reference subject + bold 3-word uppercase hook banner + sub_drop SFX.
- Scene 2 (Callout, 2.2s): Product framed top/left with 2 staggered amber-outlined feature cards popping in at frames 4 & 10.
- Scene 3 (Macro Detail, 2.0s): 1.45x macro crop zooming onto hero texture/dial with animated underline and pop SFX.
- Scene 4 (Proof, 2.4s): High-contrast count-up metric card + floating reference thumbnail.
- Scene 5 (CTA, 2.2s): Full hero lockup + pulsing amber CTA pill inside Reels safe zone.

## Narration & Sound Design
- **Recommended Voices:** `liam-ca-direct, andrew-creator-warm, aria-us-dynamic` (TTS speed `1.08x`)
- **SFX & BGM Recipe:** sub_drop on Scene 1, crisp pop on each callout card, whoosh between every cut.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Hormozi Punch" (hormozi-punch) graphic style.
Use Deep obsidian (#090B10) with high-energy amber (#FFD60A) radial rim glow behind the reference subject.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 11, stiffness: 210, mass: 0.75 (snappy overshoot)).
Keep spoken narration conversational at ~2.5 words/sec matched to [1.8, 2.2, 2.0, 2.4, 2.0, 2.6], voiced by liam-ca-direct.
Add sub_drop on Scene 1, crisp pop on each callout card, whoosh between every cut. and subject-aware hormozi-pop kinetic captions inside Reels safe zones.
```
