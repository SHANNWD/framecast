# Graphic Style Prompt Blueprint: Glassmorphism SaaS (`glassmorphism-saas`)

> **Vibe:** Apple/Linear-inspired frosted glass UI cards floating over rich mesh gradients with crisp blue (#60A5FA) accents.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `glass-card` (font size `58`, `3` words/line, uppercase=`False`)
- **Color Palette:** Primary `#F8FAFC`, Accent `#60A5FA`, Contrast `1.08`, Saturation `1.06`, Vignette `0.22`
- **Pacing & Transition:** Avg `2.6s` cuts (`[2.2, 2.6, 2.4, 2.8, 2.6]`), transition=`crossfade`
- **Remotion Spring Physics:** `damping: 15, stiffness: 160, mass: 0.9`

## Backdrop & Graphic Elements
- **Backdrop:** Deep indigo-slate (#0B1020) with slow-drifting blue/indigo frosted mesh orbs.
- **On-Screen Graphics:** Translucent frosted cards (rgba white 12%, 1px bright border), floating notification pills, and UI metric cards.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 2.2s): Glass hero frame scales in around reference product/UI with floating status badge.
- Scene 2 (Feature Cards, 2.6s): Staggered 3-row glassmorphic feature stack sliding up cleanly.
- Scene 3 (Focus Zoom, 2.4s): Glass spotlight card zooming onto key hardware/UI detail.
- Scene 4 (Metrics, 2.8s): Frosted KPI card with animated count-up numbers.
- Scene 5 (CTA, 2.6s): Glass dock end-card with bright CTA button.

## Narration & Sound Design
- **Recommended Voices:** `emma-editorial-soft, andrew-creator-warm, jenny-us-clear` (TTS speed `1.04x`)
- **SFX & BGM Recipe:** Subtle UI pop on glass card entrances + smooth whoosh.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Glassmorphism SaaS" (glassmorphism-saas) graphic style.
Use Deep indigo-slate (#0B1020) with slow-drifting blue/indigo frosted mesh orbs.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 15, stiffness: 160, mass: 0.9).
Keep spoken narration conversational at ~2.5 words/sec matched to [2.2, 2.6, 2.4, 2.8, 2.6], voiced by emma-editorial-soft.
Add Subtle UI pop on glass card entrances + smooth whoosh. and subject-aware glass-card kinetic captions inside Reels safe zones.
```
