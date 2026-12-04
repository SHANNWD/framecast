# Graphic Style Prompt Blueprint: Anamorphic Cinema (`anamorphic-cinema`)

> **Vibe:** True 2.35:1 anamorphic letterbox matte bars, moody amber film grade, and unhurried 3.6s director cuts.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `cinematic-letterbox` (font size `50`, `4` words/line, uppercase=`False`)
- **Color Palette:** Primary `#F1F5F9`, Accent `#F59E0B`, Contrast `1.14`, Saturation `0.94`, Vignette `0.45`
- **Pacing & Transition:** Avg `3.6s` cuts (`[3.2, 3.8, 3.5, 4.0]`), transition=`crossfade`
- **Remotion Spring Physics:** `damping: 24, stiffness: 85, mass: 1.25`

## Backdrop & Graphic Elements
- **Backdrop:** Cinema black (#050508) with subtle anamorphic horizontal amber lens flare.
- **On-Screen Graphics:** Top & bottom 10% cinema letterbox bars, minimal director credit tag, and clean movie subtitles.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 3.2s): Anamorphic wide opening with subtle lens flare sweep.
- Scene 2 (Story Beat, 3.8s): Slow push-in on reference subject between cinema bars.
- Scene 3 (Macro Film, 3.5s): Intimate detail crop with subtle film grain.
- Scene 4 (Climax, 4.0s): Dramatic wide reveal with understated title card.
- Scene 5 (End Credit, 3.6s): Clean cinematic fade-out lockup.

## Narration & Sound Design
- **Recommended Voices:** `ryan-uk-cinematic, brian-documentary, christopher-us-trailer` (TTS speed `0.96x`)
- **SFX & BGM Recipe:** Deep sub_drop on opening + soft cinema whoosh.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Anamorphic Cinema" (anamorphic-cinema) graphic style.
Use Cinema black (#050508) with subtle anamorphic horizontal amber lens flare.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 24, stiffness: 85, mass: 1.25).
Keep spoken narration conversational at ~2.5 words/sec matched to [3.2, 3.8, 3.5, 4.0], voiced by ryan-uk-cinematic.
Add Deep sub_drop on opening + soft cinema whoosh. and subject-aware cinematic-letterbox kinetic captions inside Reels safe zones.
```
