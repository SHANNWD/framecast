# Graphic Style Prompt Blueprint: Vogue Quote Story (`vogue-quote-story`)

> **Vibe:** High-fashion magazine story with serif quote blocks, vertical gold rule (#EAB308), and graceful crossfades.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `editorial-quote` (font size `52`, `4` words/line, uppercase=`False`)
- **Color Palette:** Primary `#F8FAFC`, Accent `#EAB308`, Contrast `1.07`, Saturation `0.9`, Vignette `0.25`
- **Pacing & Transition:** Avg `3.4s` cuts (`[3.0, 3.6, 3.2, 3.8]`), transition=`crossfade`
- **Remotion Spring Physics:** `damping: 22, stiffness: 90, mass: 1.2`

## Backdrop & Graphic Elements
- **Backdrop:** Editorial obsidian (#0E0E12) with warm champagne vignette.
- **On-Screen Graphics:** Vertical gold accent rule, issue-number eyebrow, and refined serif pull-quotes.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 3.0s): Graceful fade-up of reference subject with editorial issue tag.
- Scene 2 (Craft Story, 3.6s): Tall portrait frame with vertical gold quote accent.
- Scene 3 (Macro Silk, 3.2s): Unhurried detail pan.
- Scene 4 (Pull Quote, 3.8s): Centered magazine serif statement.
- Scene 5 (Close, 3.4s): Minimal luxury signature frame.

## Narration & Sound Design
- **Recommended Voices:** `sonia-uk-luxury, clara-ca-warm, connor-ie-story` (TTS speed `0.96x`)
- **SFX & BGM Recipe:** Subtle cinema swell; no jarring pops.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Vogue Quote Story" (vogue-quote-story) graphic style.
Use Editorial obsidian (#0E0E12) with warm champagne vignette.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 22, stiffness: 90, mass: 1.2).
Keep spoken narration conversational at ~2.5 words/sec matched to [3.0, 3.6, 3.2, 3.8], voiced by sonia-uk-luxury.
Add Subtle cinema swell; no jarring pops. and subject-aware editorial-quote kinetic captions inside Reels safe zones.
```
