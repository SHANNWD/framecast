# Graphic Style Prompt Blueprint: Indie Founder Log (`indie-founder-log`)

> **Vibe:** Authentic build-in-public founder reel with frosted glass cards, emerald (#34D399) highlights, and whip cuts.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `glass-card` (font size `58`, `3` words/line, uppercase=`False`)
- **Color Palette:** Primary `#F8FAFC`, Accent `#34D399`, Contrast `1.1`, Saturation `1.05`, Vignette `0.24`
- **Pacing & Transition:** Avg `2.2s` cuts (`[1.8, 2.2, 2.1, 2.4, 2.3]`), transition=`whip`
- **Remotion Spring Physics:** `damping: 14, stiffness: 175, mass: 0.85`

## Backdrop & Graphic Elements
- **Backdrop:** Cool slate (#0C121E) with mint/emerald ambient glow.
- **On-Screen Graphics:** Day-counter pill, glassmorphic milestone card, and star/metric counter.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 1.8s): Founder hook badge + clean subject reveal.
- Scene 2 (What I Built, 2.2s): Staggered glass build-log cards.
- Scene 3 (Detail Proof, 2.1s): Zoom onto product/UI highlight.
- Scene 4 (Traction Metric, 2.4s): Count-up milestone card.
- Scene 5 (CTA, 2.3s): Star/follow CTA.

## Narration & Sound Design
- **Recommended Voices:** `guy-us-casual, andrew-creator-warm, neerja-in-expressive` (TTS speed `1.07x`)
- **SFX & BGM Recipe:** UI pop + crisp whip whoosh.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Indie Founder Log" (indie-founder-log) graphic style.
Use Cool slate (#0C121E) with mint/emerald ambient glow.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 14, stiffness: 175, mass: 0.85).
Keep spoken narration conversational at ~2.5 words/sec matched to [1.8, 2.2, 2.1, 2.4, 2.3], voiced by guy-us-casual.
Add UI pop + crisp whip whoosh. and subject-aware glass-card kinetic captions inside Reels safe zones.
```
