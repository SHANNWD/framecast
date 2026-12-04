# Graphic Style Prompt Blueprint: Comic Pop Viral (`comic-pop-viral`)

> **Vibe:** Graphic-novel pop art with heavy black ink outlines, yellow (#FDE047) sticker badges, and bouncy zoom punches.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `comic-burst` (font size `70`, `2` words/line, uppercase=`True`)
- **Color Palette:** Primary `#FFFFFF`, Accent `#FDE047`, Contrast `1.15`, Saturation `1.22`, Vignette `0.16`
- **Pacing & Transition:** Avg `2.0s` cuts (`[1.6, 2.1, 1.9, 2.2, 2.0]`), transition=`zoom_punch`
- **Remotion Spring Physics:** `damping: 9, stiffness: 240, mass: 0.7 (elastic comic bounce)`

## Backdrop & Graphic Elements
- **Backdrop:** Deep ink slate (#12131A) with subtle halftone dot pattern and vivid yellow/cyan bursts.
- **On-Screen Graphics:** Thick 3px black-bordered comic panels, tilted starburst sticker tags, and bold outlined captions.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 1.6s): Tilted yellow sticker badge + punchy zoom onto subject.
- Scene 2 (Panel Split, 2.1s): Comic-bordered callout bubbles popping in around product.
- Scene 3 (Action Zoom, 1.9s): Dynamic diagonal crop with motion accents.
- Scene 4 (Big Number, 2.2s): Starburst stat badge.
- Scene 5 (CTA, 2.0s): Bold comic banner CTA.

## Narration & Sound Design
- **Recommended Voices:** `aria-us-dynamic, libby-uk-bright, andrew-creator-warm` (TTS speed `1.08x`)
- **SFX & BGM Recipe:** Bouncy pop + comic whoosh.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Comic Pop Viral" (comic-pop-viral) graphic style.
Use Deep ink slate (#12131A) with subtle halftone dot pattern and vivid yellow/cyan bursts.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 9, stiffness: 240, mass: 0.7 (elastic comic bounce)).
Keep spoken narration conversational at ~2.5 words/sec matched to [1.6, 2.1, 1.9, 2.2, 2.0], voiced by aria-us-dynamic.
Add Bouncy pop + comic whoosh. and subject-aware comic-burst kinetic captions inside Reels safe zones.
```
