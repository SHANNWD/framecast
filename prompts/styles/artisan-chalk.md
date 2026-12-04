# Graphic Style Prompt Blueprint: Artisan Chalk (`artisan-chalk`)

> **Vibe:** Cozy craft & specialty cafe aesthetic with warm cream outlines, golden tones, and inviting storytelling pace.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `chalk-sketch` (font size `56`, `3` words/line, uppercase=`False`)
- **Color Palette:** Primary `#FEF3C7`, Accent `#FDE68A`, Contrast `1.05`, Saturation `1.04`, Vignette `0.22`
- **Pacing & Transition:** Avg `2.9s` cuts (`[2.5, 3.0, 2.8, 3.2, 2.9]`), transition=`crossfade`
- **Remotion Spring Physics:** `damping: 17, stiffness: 130, mass: 1.0`

## Backdrop & Graphic Elements
- **Backdrop:** Warm espresso charcoal (#1A1714) with toasted amber (#FDE68A) ambient glow.
- **On-Screen Graphics:** Hand-crafted chalk-outlined pills, warm coffee/craft badges, and cozy rounded callouts.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 2.5s): Warm push-in on reference image with cozy amber rim glow.
- Scene 2 (Craft Notes, 3.0s): 3 tasting/craft notes appearing in cream-outlined cards.
- Scene 3 (Detail Pour, 2.8s): Close-up texture crop.
- Scene 4 (Ritual Metric, 3.2s): Clean ritual timing badge.
- Scene 5 (CTA, 2.9s): Warm inviting sign-off card.

## Narration & Sound Design
- **Recommended Voices:** `molly-nz-fresh, connor-ie-story, andrew-creator-warm` (TTS speed `1.0x`)
- **SFX & BGM Recipe:** Gentle organic shutter + warm ambient BGM.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Artisan Chalk" (artisan-chalk) graphic style.
Use Warm espresso charcoal (#1A1714) with toasted amber (#FDE68A) ambient glow.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 17, stiffness: 130, mass: 1.0).
Keep spoken narration conversational at ~2.5 words/sec matched to [2.5, 3.0, 2.8, 3.2, 2.9], voiced by molly-nz-fresh.
Add Gentle organic shutter + warm ambient BGM. and subject-aware chalk-sketch kinetic captions inside Reels safe zones.
```
