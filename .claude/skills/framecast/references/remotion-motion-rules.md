# Remotion Motion Graphics Rules (Deterministic Frame Rendering)

Adapted from industry-best Remotion agent skill patterns (`remotion-dev/skills` & `Remocn`):

1. **Deterministic Timing Only**
   - Always drive every animation from `useCurrentFrame()` and `useVideoConfig()` (`fps`, `durationInFrames`, `width`, `height`).
   - **NEVER** use `setTimeout`, `setInterval`, `requestAnimationFrame`, CSS `@keyframes`, CSS `transition`, or unseeded `Math.random()`.
   - Use Remotion's `random(seed)` for any deterministic procedural scatter/particles.

2. **Non-Linear Physics & Clamped Interpolation**
   - Use `spring({ frame, fps, config: { damping: 14, stiffness: 160, mass: 0.9 } })` for entrances, cards, logos, and scale pops.
   - Always pass `{ extrapolateLeft: "clamp", extrapolateRight: "clamp" }` to `interpolate(...)`.
   - Avoid robotic linear ramps for UI motion; pair `Easing.bezier(0.16, 1, 0.3, 1)` (`easeOutExpo`) or `spring` for crisp deceleration.

3. **Staggered Choreography (3–6 Frame Offsets)**
   - Never animate every element on frame `0` simultaneously.
   - Stagger:
     - Backdrop / ambient light: frame `0`
     - Hero reference image / subject: frame `2`
     - Eyebrow / role badge: frame `5`
     - Main headline: frame `8`
     - Callout pills / specs: frames `12, 16, 20`

4. **Multi-Layer Composition Stack**
   - Layer 1: Animated radial mesh gradient or parallax backdrop (`MeshBackdrop`)
   - Layer 2: Reference image(s) with smooth zoom/tilt, drop shadow, and subtle rim highlight
   - Layer 3: Scene-specific SVG/UI cards, callouts, count-up metrics, or terminal blocks
   - Layer 4: Style-specific framing (letterbox bars, cyber brackets, film grain/vignette)
   - Layer 5: Subject-aware kinetic captions (`KineticCaptions`) locked inside Reels safe zones

5. **Assets & Audio**
   - Always resolve local images/audio placed in `remotion/public/` with `staticFile("assets/...")`.
   - Use `<Series>` or `@remotion/transitions` (`TransitionSeries`) for multi-scene pacing matched to the StylePack's `shot_durations`.
