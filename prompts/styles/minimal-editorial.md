# Graphic Style Prompt Blueprint: Minimal Editorial (`minimal-editorial`)

> **Vibe:** Quiet luxury brand storytelling with refined serif typography, generous negative space, and warm amber accents.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `minimal-serif` (font size `52`, `4` words/line, uppercase=`False`)
- **Color Palette:** Primary `#FAFAFA`, Accent `#F59E0B`, Contrast `1.04`, Saturation `0.96`, Vignette `0.15`
- **Pacing & Transition:** Avg `3.2s` cuts (`[2.8, 3.4, 3.0, 3.2, 3.6]`), transition=`crossfade`
- **Remotion Spring Physics:** `damping: 22, stiffness: 95, mass: 1.15 (silky luxury ease)`

## Backdrop & Graphic Elements
- **Backdrop:** Warm charcoal (#111010) with whisper-soft amber (#F59E0B) gradient wash.
- **On-Screen Graphics:** Thin 1px hairline borders, wide-tracked uppercase eyebrow labels, and clean editorial serif titles.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 2.8s): Slow pull-out reveal of reference subject framed inside a thin 1px editorial border.
- Scene 2 (Philosophy, 3.4s): Split editorial layout with calm serif callout and generous margin.
- Scene 3 (Texture, 3.0s): Macro detail glide highlighting surface finish.
- Scene 4 (Statement, 3.2s): Minimal centered quote over soft blurred reference backdrop.
- Scene 5 (Sign-off, 3.6s): Brand mark + minimal URL/handle lockup.

## Narration & Sound Design
- **Recommended Voices:** `sonia-uk-luxury, clara-ca-warm, ryan-uk-cinematic` (TTS speed `0.96x`)
- **SFX & BGM Recipe:** Minimal soft ambient pad; no harsh transition clicks.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Minimal Editorial" (minimal-editorial) graphic style.
Use Warm charcoal (#111010) with whisper-soft amber (#F59E0B) gradient wash.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 22, stiffness: 95, mass: 1.15 (silky luxury ease)).
Keep spoken narration conversational at ~2.5 words/sec matched to [2.8, 3.4, 3.0, 3.2, 3.6], voiced by sonia-uk-luxury.
Add Minimal soft ambient pad; no harsh transition clicks. and subject-aware minimal-serif kinetic captions inside Reels safe zones.
```
