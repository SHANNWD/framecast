# Graphic Style Prompt Blueprint: Cinematic Doc (`cinematic-doc`)

> **Vibe:** Atmospheric mini-documentary pacing (3.8s breathing room), cool slate teal highlights, smooth crossfades, and pill karaoke subtitles.

## Visual & Motion Tokens
- **Aspect Ratio:** `9:16` @ `30 fps`
- **Caption Graphic Preset:** `karaoke-pill` (font size `56`, `4` words/line, uppercase=`False`)
- **Color Palette:** Primary `#F8FAFC`, Accent `#38BDF8`, Contrast `1.1`, Saturation `0.92`, Vignette `0.42`
- **Pacing & Transition:** Avg `3.8s` cuts (`[3.2, 4.0, 3.6, 4.2, 3.8]`), transition=`crossfade`
- **Remotion Spring Physics:** `damping: 20, stiffness: 100, mass: 1.2 (weighted cinema glide)`

## Backdrop & Graphic Elements
- **Backdrop:** Midnight slate (#0B1120) with soft sky-blue (#38BDF8) atmospheric haze and subtle film grain overlay.
- **On-Screen Graphics:** Minimal thin-line chapter markers (01 / 02 / 03), subtle rule dividers, and floating glass caption pills.

## Multi-Scene Choreography Prompt (LLM Director Script)
- Scene 1 (Hook, 3.2s): Slow contemplative push-in with subtle depth vignette and clean chapter badge.
- Scene 2 (Origin/Detail, 4.0s): Reference image framed with gentle horizontal parallax + 2 understated side annotations.
- Scene 3 (Craft Macro, 3.6s): Slow diagonal Ken Burns crop highlighting material craftsmanship.
- Scene 4 (Quote/Proof, 4.2s): Centered documentary thesis statement over dimmed parallax reference backdrop.
- Scene 5 (Outro, 3.8s): Pull-out wide shot fading cleanly into title lockup.

## Narration & Sound Design
- **Recommended Voices:** `brian-documentary, ryan-uk-cinematic, thomas-uk-podcast` (TTS speed `0.98x`)
- **SFX & BGM Recipe:** Soft atmospheric whoosh on major chapter transitions; ducked ambient BGM at -12 dB.

## Copy-Paste LLM Prompt Template
```text
Direct a FrameCast Remotion video in the "Cinematic Doc" (cinematic-doc) graphic style.
Use Midnight slate (#0B1120) with soft sky-blue (#38BDF8) atmospheric haze and subtle film grain overlay.
Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring(damping: 20, stiffness: 100, mass: 1.2 (weighted cinema glide)).
Keep spoken narration conversational at ~2.5 words/sec matched to [3.2, 4.0, 3.6, 4.2, 3.8], voiced by brian-documentary.
Add Soft atmospheric whoosh on major chapter transitions; ducked ambient BGM at -12 dB. and subject-aware karaoke-pill kinetic captions inside Reels safe zones.
```
