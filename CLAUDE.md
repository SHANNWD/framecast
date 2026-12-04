# CLAUDE.md — FrameCast Agentic Video Studio

You are connected to **FrameCast**, a code-driven (Remotion `.tsx`/`.js` + Python Audio/SFX/Vision QA) video generation studio.

When a user gives you an **idea**, **reference image(s)**, and/or **reference video**, **do not** settle for a single static Ken Burns image. Instead, follow the FrameCast Skill workflow:

1. **Read the Skill:** Load `.claude/skills/framecast/SKILL.md` (or `skills/framecast/SKILL.md`).
2. **Load the Graphic Style Blueprint:** Read the detailed prompt script for the chosen style in `prompts/styles/<slug>.md` (or via MCP tool `get_style_blueprint`).
3. **Write Natural Human Narration:** Craft conversational, hook-driven spoken narration tailored to one of the 20 voice profiles in `src/framecast/voices.py` (`andrew-creator-warm`, `ava-natural-storyteller`, etc.), avoiding robotic phrasing.
4. **Source Audio & SFX:** Synthesize voiceover + Earshot/Openverse SFX + commercial-safe Openverse BGM using `framecast` audio/SFX tools.
5. **Compose Real Multi-Scene Motion Graphics in Remotion (`remotion/`):**
   - Use deterministic Remotion hooks (`useCurrentFrame`, `useVideoConfig`, `spring`, clamped `interpolate`, `Series`, `staticFile`).
   - Build distinct visual scenes (Hero Reveal, Feature Callout Cards, Macro Detail Zoom, Metric/Proof Card, Editorial Quote, CTA End-Card) using the reference image(s), SVG/UI accents, animated backdrops, and subject-aware kinetic captions.
6. **Render & Verify:** Render via `npx remotion render` (or `framecast create ... --backend remotion`) and verify the output `.mp4`.
