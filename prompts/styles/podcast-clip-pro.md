# Graphic Style Prompt Blueprint: Podcast Clip Pro (`podcast-clip-pro`)

> **Vibe:** Studio-lit conversational clip framing with clean 3-word karaoke pill captions and balanced 3.0s cuts.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `karaoke-pill` (font size `60`, `3` words/line, uppercase=`False`)
- **Color Palette:** Primary `#FFFFFF`, Accent `#F59E0B`, Contrast `1.08`, Saturation `1.06`, Vignette `0.2`
- **Pacing & Transition:** Avg `3.0s` cuts (`[2.6, 3.2, 2.9, 3.3]`), transition=`cut`
- **Remotion Spring Physics:** `damping: 16, stiffness: 145, mass: 0.95`

## Backdrop & Graphic Elements
- **Backdrop:** Warm studio charcoal (#141418) with soft amber key light.
- **On-Screen Graphics:** Speaker/topic lower-third badge, subtle waveform/accent bar, and readable pill captions.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 2.6s): Speaker/subject intro with topic pill.
- Scene 2 (Key Takeaway, 3.2s): Highlighted takeaway card beside subject.
- Scene 3 (Detail/B-Roll, 2.9s): Smooth zoom emphasis.
- Scene 4 (Quote Card, 3.3s): Pull-quote summary badge.
- Scene 5 (CTA, 3.0s): Follow/save prompt.

## Narration & Sound Design
- **Recommended Voices:** `thomas-uk-podcast, brian-documentary, jenny-us-clear` (TTS speed `1.02x`)
- **SFX & BGM Recipe:** Clean subtle transition pop; low BGM.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Podcast Clip Pro" (podcast-clip-pro) graphic style.
Use Warm studio charcoal (#141418) with soft amber key light.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 16, stiffness: 145, mass: 0.95).
Keep spoken narration conversational at ~2.5 words/sec matched to [2.6, 3.2, 2.9, 3.3], voiced by thomas-uk-podcast.
Add Clean subtle transition pop; low BGM. and subject-aware karaoke-pill kinetic captions inside Reels safe zones.
```
