# Natural Human Narration & Earshot/Openverse SFX Guide

## 1. Writing Natural Human Spoken Scripts (Not Robotic Brochure Text)
- **Write for the ear, not the eye:** Use contractions (`it's`, `you'll`, `don't`), short 5–11 word sentences, and conversational transitions (`Look at that dial.`, `Here's the wild part.`, `And wait till you hear this.`).
- **Beat pacing (~2.4 words/sec):** A 2.2-second shot holds **5–6 spoken words** cleanly. Overstuffing forces fast robotic TTS.
- **Micro-pauses for realism:** Use em-dashes (`—`) and ellipses (`...`) sparingly where a human speaker takes a breath before a reveal (`Stop scrolling — look at this matte-black finish.`).
- **4-Beat Viral Arc:**
  1. `hook` (1.5–2.2s): Pattern interrupt or bold sensory claim (`Forget noisy café lines.`).
  2. `body` (2.0–2.8s): Specific tactile detail visible in the reference image (`Brushed copper accents. Nine-bar precision.`).
  3. `proof` (2.0–2.8s): Concrete outcome or speed (`Cafe crema in thirty seconds flat.`).
  4. `cta` (2.0–2.6s): Natural human close (`Save this for your morning setup.`).

## 2. Matching the 20 Narration Voices
- **Product / Lifestyle Reels:** `andrew-creator-warm`, `ava-natural-storyteller`, `natasha-au-friendly`, `molly-nz-fresh`
- **Luxury / Editorial:** `sonia-uk-luxury`, `ryan-uk-cinematic`, `clara-ca-warm`
- **Tech / SaaS / Dev:** `emma-editorial-soft`, `prabhat-in-calm`, `neerja-in-expressive`, `guy-us-casual`
- **High-Energy / Hooks / Fitness:** `liam-ca-direct`, `aria-us-dynamic`, `libby-uk-bright`, `christopher-us-trailer`
- **Documentary / Podcast:** `brian-documentary`, `thomas-uk-podcast`, `connor-ie-story`, `william-au-confident`, `jenny-us-clear`

## 3. Sound Design (Earshot + Openverse API + Procedural)
- Layer subtle **whoosh** or **pop** SFX (`-6 dB` to `-9 dB` relative to voice) 80–100ms before major scene cuts.
- Use `sub_drop` on the opening hook or metric reveal.
- Use `shutter` on macro detail crops or photo reveals.
- Keep Openverse BGM ducked at `-14 dB` to `-18 dB` under voiceover so every syllable stays crisp.
