# Graphic Style Prompt Blueprint: Bicolor Streetwear (`bicolor-streetwear`)

> **Vibe:** High-fashion streetwear zine look with alternating solid orange/obsidian caption blocks and sharp snap cuts.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `split-bicolor` (font size `68`, `2` words/line, uppercase=`True`)
- **Color Palette:** Primary `#FFFFFF`, Accent `#F97316`, Contrast `1.16`, Saturation `1.08`, Vignette `0.24`
- **Pacing & Transition:** Avg `1.8s` cuts (`[1.5, 1.9, 1.7, 2.0, 1.8]`), transition=`cut`
- **Remotion Spring Physics:** `damping: 11, stiffness: 220, mass: 0.75`

## Backdrop & Graphic Elements
- **Backdrop:** Stark matte black (#0D0E12) with bold safety-orange (#F97316) geometric blocks.
- **On-Screen Graphics:** Oversized condensed headlines, drop-number stickers, and split-screen bicolor bands.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 1.5s): Full-frame snap cut with bold bicolor Drop Badge.
- Scene 2 (Feature Stack, 1.9s): Asymmetric crop + alternating orange/black feature strips.
- Scene 3 (Texture Close-Up, 1.7s): Rapid macro push onto silhouette/details.
- Scene 4 (Limited Spec, 2.0s): Oversized typographic number callout.
- Scene 5 (CTA, 1.8s): High-contrast streetwear end-card.

## Narration & Sound Design
- **Recommended Voices:** `liam-ca-direct, aria-us-dynamic, william-au-confident` (TTS speed `1.12x`)
- **SFX & BGM Recipe:** Hard shutter click + punchy sub_drop.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Bicolor Streetwear" (bicolor-streetwear) graphic style.
Use Stark matte black (#0D0E12) with bold safety-orange (#F97316) geometric blocks.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 11, stiffness: 220, mass: 0.75).
Keep spoken narration conversational at ~2.5 words/sec matched to [1.5, 1.9, 1.7, 2.0, 1.8], voiced by liam-ca-direct.
Add Hard shutter click + punchy sub_drop. and subject-aware split-bicolor kinetic captions inside Reels safe zones.
```
