"""Detailed graphic style prompt blueprints for LLM Directors (Claude, Gemini, OpenAI) and Remotion."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from framecast.models import list_style_packs

STYLE_SPECS: Dict[str, Dict[str, object]] = {
    "hormozi-punch": {
        "vibe": "High-energy creator hook with rapid 2.2s zoom punches, stark black/amber contrast, and oversized 2-word uppercase pop captions.",
        "spring": "damping: 11, stiffness: 210, mass: 0.75 (snappy overshoot)",
        "backdrop": "Deep obsidian (#090B10) with high-energy amber (#FFD60A) radial rim glow behind the reference subject.",
        "graphics": "Thick rounded pill badges, bold directional SVG arrows pointing to key product details, and kinetic count-up stat badges.",
        "scenes": [
            "Scene 1 (Hook, 1.8s): Fast zoom_punch entrance (scale 1.18 -> 1.0) on reference subject + bold 3-word uppercase hook banner + sub_drop SFX.",
            "Scene 2 (Callout, 2.2s): Product framed top/left with 2 staggered amber-outlined feature cards popping in at frames 4 & 10.",
            "Scene 3 (Macro Detail, 2.0s): 1.45x macro crop zooming onto hero texture/dial with animated underline and pop SFX.",
            "Scene 4 (Proof, 2.4s): High-contrast count-up metric card + floating reference thumbnail.",
            "Scene 5 (CTA, 2.2s): Full hero lockup + pulsing amber CTA pill inside Reels safe zone.",
        ],
        "voices": "liam-ca-direct, andrew-creator-warm, aria-us-dynamic",
        "sfx": "sub_drop on Scene 1, crisp pop on each callout card, whoosh between every cut.",
    },
    "cinematic-doc": {
        "vibe": "Atmospheric mini-documentary pacing (3.8s breathing room), cool slate teal highlights, smooth crossfades, and pill karaoke subtitles.",
        "spring": "damping: 20, stiffness: 100, mass: 1.2 (weighted cinema glide)",
        "backdrop": "Midnight slate (#0B1120) with soft sky-blue (#38BDF8) atmospheric haze and subtle film grain overlay.",
        "graphics": "Minimal thin-line chapter markers (01 / 02 / 03), subtle rule dividers, and floating glass caption pills.",
        "scenes": [
            "Scene 1 (Hook, 3.2s): Slow contemplative push-in with subtle depth vignette and clean chapter badge.",
            "Scene 2 (Origin/Detail, 4.0s): Reference image framed with gentle horizontal parallax + 2 understated side annotations.",
            "Scene 3 (Craft Macro, 3.6s): Slow diagonal Ken Burns crop highlighting material craftsmanship.",
            "Scene 4 (Quote/Proof, 4.2s): Centered documentary thesis statement over dimmed parallax reference backdrop.",
            "Scene 5 (Outro, 3.8s): Pull-out wide shot fading cleanly into title lockup.",
        ],
        "voices": "brian-documentary, ryan-uk-cinematic, thomas-uk-podcast",
        "sfx": "Soft atmospheric whoosh on major chapter transitions; ducked ambient BGM at -12 dB.",
    },
    "ugc-product-fast": {
        "vibe": "High-converting daytime UGC commercial built around product reference photos, crisp emerald accents, and boxed word highlights.",
        "spring": "damping: 13, stiffness: 185, mass: 0.8 (crisp modern bounce)",
        "backdrop": "Clean dark studio slate (#111827) with fresh emerald (#22C55E) rim accent and subtle specular sweep.",
        "graphics": "Verified checkmark pills, 3-item benefit checklist sliding in sequentially, and fast product spec tags.",
        "scenes": [
            "Scene 1 (Hook, 1.5s): Instant hero snap with floating rating pill and problem/solution hook.",
            "Scene 2 (Benefits, 2.0s): Product framed top-center while 3 crisp benefit badges stagger below at frames 3, 8, 13.",
            "Scene 3 (Detail Zoom, 1.8s): Tight crop onto the core mechanism with pulsing emerald hotspot ring.",
            "Scene 4 (Speed Metric, 2.2s): Big bold proof number + checkmarks.",
            "Scene 5 (CTA, 2.5s): Product hero + Save/Shop CTA card inside Reels safe zone.",
        ],
        "voices": "ava-natural-storyteller, andrew-creator-warm, natasha-au-friendly",
        "sfx": "pop SFX on each benefit badge entrance + fast whoosh on cuts.",
    },
    "neon-tech-reel": {
        "vibe": "Electric AI & developer showcase with glowing cyan/violet halos, whip transitions, and luminous neon-glow captions.",
        "spring": "damping: 12, stiffness: 195, mass: 0.85",
        "backdrop": "Void black (#07080F) with dual cyan (#22D3EE) and violet (#A855F7) moving mesh orbs and subtle dot-grid.",
        "graphics": "Glowing border cards, animated status pills, and neon SVG sweep lines.",
        "scenes": [
            "Scene 1 (Hook, 1.8s): Neon rim glow sweeps across reference subject + bold glowing headline.",
            "Scene 2 (Stack/Specs, 2.4s): Subject framed cleanly beside 3 glowing spec chips staggered in.",
            "Scene 3 (Macro Tech, 2.2s): Zoomed detail with animated horizontal scan beam.",
            "Scene 4 (Benchmark, 2.6s): Animated metric ring / count-up counter with neon glow.",
            "Scene 5 (CTA, 2.4s): Clean repo/product end-card with glowing CTA pill.",
        ],
        "voices": "emma-editorial-soft, prabhat-in-calm, neerja-in-expressive",
        "sfx": "Digital pop + whip whoosh between cuts.",
    },
    "minimal-editorial": {
        "vibe": "Quiet luxury brand storytelling with refined serif typography, generous negative space, and warm amber accents.",
        "spring": "damping: 22, stiffness: 95, mass: 1.15 (silky luxury ease)",
        "backdrop": "Warm charcoal (#111010) with whisper-soft amber (#F59E0B) gradient wash.",
        "graphics": "Thin 1px hairline borders, wide-tracked uppercase eyebrow labels, and clean editorial serif titles.",
        "scenes": [
            "Scene 1 (Hook, 2.8s): Slow pull-out reveal of reference subject framed inside a thin 1px editorial border.",
            "Scene 2 (Philosophy, 3.4s): Split editorial layout with calm serif callout and generous margin.",
            "Scene 3 (Texture, 3.0s): Macro detail glide highlighting surface finish.",
            "Scene 4 (Statement, 3.2s): Minimal centered quote over soft blurred reference backdrop.",
            "Scene 5 (Sign-off, 3.6s): Brand mark + minimal URL/handle lockup.",
        ],
        "voices": "sonia-uk-luxury, clara-ca-warm, ryan-uk-cinematic",
        "sfx": "Minimal soft ambient pad; no harsh transition clicks.",
    },
    "glassmorphism-saas": {
        "vibe": "Apple/Linear-inspired frosted glass UI cards floating over rich mesh gradients with crisp blue (#60A5FA) accents.",
        "spring": "damping: 15, stiffness: 160, mass: 0.9",
        "backdrop": "Deep indigo-slate (#0B1020) with slow-drifting blue/indigo frosted mesh orbs.",
        "graphics": "Translucent frosted cards (rgba white 12%, 1px bright border), floating notification pills, and UI metric cards.",
        "scenes": [
            "Scene 1 (Hook, 2.2s): Glass hero frame scales in around reference product/UI with floating status badge.",
            "Scene 2 (Feature Cards, 2.6s): Staggered 3-row glassmorphic feature stack sliding up cleanly.",
            "Scene 3 (Focus Zoom, 2.4s): Glass spotlight card zooming onto key hardware/UI detail.",
            "Scene 4 (Metrics, 2.8s): Frosted KPI card with animated count-up numbers.",
            "Scene 5 (CTA, 2.6s): Glass dock end-card with bright CTA button.",
        ],
        "voices": "emma-editorial-soft, andrew-creator-warm, jenny-us-clear",
        "sfx": "Subtle UI pop on glass card entrances + smooth whoosh.",
    },
    "sunset-gradient": {
        "vibe": "Warm golden-hour lifestyle energy with rose-amber gradient waves and upbeat 2.1s rhythm.",
        "spring": "damping: 13, stiffness: 175, mass: 0.85",
        "backdrop": "Warm dusk gradient (#180D16) with rose (#FB7185) and amber (#F59E0B) glowing sun orbs.",
        "graphics": "Gradient-wave active word pills, warm rounded story badges, and soft sun-flare sweep.",
        "scenes": [
            "Scene 1 (Hook, 1.8s): Warm golden rim-lit reveal with gradient headline pill.",
            "Scene 2 (Lifestyle Callout, 2.2s): Reference image + 2 warm rose-accent feature tags.",
            "Scene 3 (Macro Warmth, 2.0s): Close-up detail crop with warm contrast bloom.",
            "Scene 4 (Proof, 2.4s): Bold gradient-bordered stat badge.",
            "Scene 5 (CTA, 2.1s): Upbeat gradient CTA button.",
        ],
        "voices": "ava-natural-storyteller, natasha-au-friendly, molly-nz-fresh",
        "sfx": "Warm whoosh + upbeat pop.",
    },
    "retro-arcade-80s": {
        "vibe": "Punchy 1980s arcade energy with hard offset drop shadows, cyan/yellow pixel blocks, and whip transitions.",
        "spring": "damping: 10, stiffness: 230, mass: 0.7 (arcade snap)",
        "backdrop": "Deep CRT black (#09090E) with retro cyan (#22D3EE) perspective grid and faint scanlines.",
        "graphics": "Hard-edged rectangular badges with 6px solid shadow offset, SCORE/LEVEL UP counters, and pixel dividers.",
        "scenes": [
            "Scene 1 (Hook, 1.6s): Arcade START banner + snap zoom onto reference subject.",
            "Scene 2 (Power-Ups, 2.0s): 3 retro power-up stat bars filling up beside subject.",
            "Scene 3 (Macro Boss Shot, 1.8s): Tight crop with target reticle.",
            "Scene 4 (High Score, 2.2s): Animated score counter.",
            "Scene 5 (CTA, 1.9s): PRESS SAVE / FOLLOW arcade prompt.",
        ],
        "voices": "libby-uk-bright, guy-us-casual, william-au-confident",
        "sfx": "Retro pop clicks + fast whip whoosh.",
    },
    "dev-terminal-mono": {
        "vibe": "Clean developer/hacker aesthetic with monospace terminal windows, blinking cursor caret, and emerald (#4ADE80) accents.",
        "spring": "damping: 16, stiffness: 180, mass: 0.85",
        "backdrop": "Dark IDE slate (#090D16) with subtle syntax-colored glow and faint monospace grid.",
        "graphics": "Terminal chrome bars, `$ command` typing overlays, green status badges, and JSON/spec chips.",
        "scenes": [
            "Scene 1 (Hook, 2.0s): Terminal command header typing in above reference hero.",
            "Scene 2 (Specs as Code, 2.6s): Reference subject beside a dark code/spec card showing 3 key properties.",
            "Scene 3 (Inspect Zoom, 2.4s): Detail zoom with bounding-box telemetry tag.",
            "Scene 4 (Benchmark, 2.8s): Terminal output bar showing speed/performance metric.",
            "Scene 5 (CTA, 2.5s): Repo/install command CTA card.",
        ],
        "voices": "prabhat-in-calm, guy-us-casual, emma-editorial-soft",
        "sfx": "Crisp mechanical key/UI pop + clean cut transitions.",
    },
    "bicolor-streetwear": {
        "vibe": "High-fashion streetwear zine look with alternating solid orange/obsidian caption blocks and sharp snap cuts.",
        "spring": "damping: 11, stiffness: 220, mass: 0.75",
        "backdrop": "Stark matte black (#0D0E12) with bold safety-orange (#F97316) geometric blocks.",
        "graphics": "Oversized condensed headlines, drop-number stickers, and split-screen bicolor bands.",
        "scenes": [
            "Scene 1 (Hook, 1.5s): Full-frame snap cut with bold bicolor Drop Badge.",
            "Scene 2 (Feature Stack, 1.9s): Asymmetric crop + alternating orange/black feature strips.",
            "Scene 3 (Texture Close-Up, 1.7s): Rapid macro push onto silhouette/details.",
            "Scene 4 (Limited Spec, 2.0s): Oversized typographic number callout.",
            "Scene 5 (CTA, 1.8s): High-contrast streetwear end-card.",
        ],
        "voices": "liam-ca-direct, aria-us-dynamic, william-au-confident",
        "sfx": "Hard shutter click + punchy sub_drop.",
    },
    "comic-pop-viral": {
        "vibe": "Graphic-novel pop art with heavy black ink outlines, yellow (#FDE047) sticker badges, and bouncy zoom punches.",
        "spring": "damping: 9, stiffness: 240, mass: 0.7 (elastic comic bounce)",
        "backdrop": "Deep ink slate (#12131A) with subtle halftone dot pattern and vivid yellow/cyan bursts.",
        "graphics": "Thick 3px black-bordered comic panels, tilted starburst sticker tags, and bold outlined captions.",
        "scenes": [
            "Scene 1 (Hook, 1.6s): Tilted yellow sticker badge + punchy zoom onto subject.",
            "Scene 2 (Panel Split, 2.1s): Comic-bordered callout bubbles popping in around product.",
            "Scene 3 (Action Zoom, 1.9s): Dynamic diagonal crop with motion accents.",
            "Scene 4 (Big Number, 2.2s): Starburst stat badge.",
            "Scene 5 (CTA, 2.0s): Bold comic banner CTA.",
        ],
        "voices": "aria-us-dynamic, libby-uk-bright, andrew-creator-warm",
        "sfx": "Bouncy pop + comic whoosh.",
    },
    "vogue-quote-story": {
        "vibe": "High-fashion magazine story with serif quote blocks, vertical gold rule (#EAB308), and graceful crossfades.",
        "spring": "damping: 22, stiffness: 90, mass: 1.2",
        "backdrop": "Editorial obsidian (#0E0E12) with warm champagne vignette.",
        "graphics": "Vertical gold accent rule, issue-number eyebrow, and refined serif pull-quotes.",
        "scenes": [
            "Scene 1 (Hook, 3.0s): Graceful fade-up of reference subject with editorial issue tag.",
            "Scene 2 (Craft Story, 3.6s): Tall portrait frame with vertical gold quote accent.",
            "Scene 3 (Macro Silk, 3.2s): Unhurried detail pan.",
            "Scene 4 (Pull Quote, 3.8s): Centered magazine serif statement.",
            "Scene 5 (Close, 3.4s): Minimal luxury signature frame.",
        ],
        "voices": "sonia-uk-luxury, clara-ca-warm, connor-ie-story",
        "sfx": "Subtle cinema swell; no jarring pops.",
    },
    "cyberpunk-hud": {
        "vibe": "Futuristic HUD telemetry with glowing cyan (#06B6D4) corner brackets, reticle targets, and whip cuts.",
        "spring": "damping: 13, stiffness: 190, mass: 0.85",
        "backdrop": "Deep cyber navy (#060B16) with cyan/teal scanlines and subtle radar ring.",
        "graphics": "Corner brackets around subject & captions, telemetry readouts, and target lock animations.",
        "scenes": [
            "Scene 1 (Hook, 1.9s): Target reticle locks onto reference subject + HUD boot badge.",
            "Scene 2 (Scan Specs, 2.4s): Telemetry callout lines pointing to 3 subject zones.",
            "Scene 3 (Macro Scan, 2.2s): Zoomed detail with sweeping cyan scan beam.",
            "Scene 4 (Output Telemetry, 2.6s): Animated HUD gauge / metric.",
            "Scene 5 (CTA, 2.3s): Bracketed system-ready CTA.",
        ],
        "voices": "christopher-us-trailer, prabhat-in-calm, neerja-in-expressive",
        "sfx": "Tech shutter + digital riser + whip whoosh.",
    },
    "anamorphic-cinema": {
        "vibe": "True 2.35:1 anamorphic letterbox matte bars, moody amber film grade, and unhurried 3.6s director cuts.",
        "spring": "damping: 24, stiffness: 85, mass: 1.25",
        "backdrop": "Cinema black (#050508) with subtle anamorphic horizontal amber lens flare.",
        "graphics": "Top & bottom 10% cinema letterbox bars, minimal director credit tag, and clean movie subtitles.",
        "scenes": [
            "Scene 1 (Hook, 3.2s): Anamorphic wide opening with subtle lens flare sweep.",
            "Scene 2 (Story Beat, 3.8s): Slow push-in on reference subject between cinema bars.",
            "Scene 3 (Macro Film, 3.5s): Intimate detail crop with subtle film grain.",
            "Scene 4 (Climax, 4.0s): Dramatic wide reveal with understated title card.",
            "Scene 5 (End Credit, 3.6s): Clean cinematic fade-out lockup.",
        ],
        "voices": "ryan-uk-cinematic, brian-documentary, christopher-us-trailer",
        "sfx": "Deep sub_drop on opening + soft cinema whoosh.",
    },
    "artisan-chalk": {
        "vibe": "Cozy craft & specialty cafe aesthetic with warm cream outlines, golden tones, and inviting storytelling pace.",
        "spring": "damping: 17, stiffness: 130, mass: 1.0",
        "backdrop": "Warm espresso charcoal (#1A1714) with toasted amber (#FDE68A) ambient glow.",
        "graphics": "Hand-crafted chalk-outlined pills, warm coffee/craft badges, and cozy rounded callouts.",
        "scenes": [
            "Scene 1 (Hook, 2.5s): Warm push-in on reference image with cozy amber rim glow.",
            "Scene 2 (Craft Notes, 3.0s): 3 tasting/craft notes appearing in cream-outlined cards.",
            "Scene 3 (Detail Pour, 2.8s): Close-up texture crop.",
            "Scene 4 (Ritual Metric, 3.2s): Clean ritual timing badge.",
            "Scene 5 (CTA, 2.9s): Warm inviting sign-off card.",
        ],
        "voices": "molly-nz-fresh, connor-ie-story, andrew-creator-warm",
        "sfx": "Gentle organic shutter + warm ambient BGM.",
    },
    "luxury-gold-noir": {
        "vibe": "Obsidian noir lighting with champagne gold (#D4AF37) typography and slow regal camera motion.",
        "spring": "damping: 24, stiffness: 88, mass: 1.25",
        "backdrop": "Pure obsidian (#080706) with subtle brushed-gold specular sheen.",
        "graphics": "Gold hairline frames, serif quote bars, and understated numeric specifications.",
        "scenes": [
            "Scene 1 (Hook, 2.8s): Gold rim light glides across dark reference hero.",
            "Scene 2 (Craftsmanship, 3.4s): Staggered gold-ruled spec callouts.",
            "Scene 3 (Macro Gold, 3.2s): Slow macro pan on metallic/matte finish.",
            "Scene 4 (Prestige Proof, 3.8s): Minimal gold stat lockup.",
            "Scene 5 (Close, 3.3s): Signature luxury CTA.",
        ],
        "voices": "sonia-uk-luxury, ryan-uk-cinematic, christopher-us-trailer",
        "sfx": "Deep subtle sub_drop; restrained elegance.",
    },
    "fitness-adrenaline": {
        "vibe": "Explosive 1.6s cuts, crimson (#EF4444) high-contrast pop, and relentless athletic cadence.",
        "spring": "damping: 10, stiffness: 240, mass: 0.7",
        "backdrop": "Dark carbon (#0A0A0D) with crimson pulse glow.",
        "graphics": "Bold uppercase sprint counters, intense impact badges, and rapid zoom punches.",
        "scenes": [
            "Scene 1 (Hook, 1.3s): Hard zoom punch + crimson hook.",
            "Scene 2 (Split Specs, 1.6s): Rapid 2-badge stack.",
            "Scene 3 (Macro Grit, 1.5s): High-contrast detail flash.",
            "Scene 4 (PR Metric, 1.8s): Explosive count-up number.",
            "Scene 5 (CTA, 1.6s): Fast action callout.",
        ],
        "voices": "liam-ca-direct, william-au-confident, christopher-us-trailer",
        "sfx": "Sub_drop + fast punchy whooshes on every cut.",
    },
    "podcast-clip-pro": {
        "vibe": "Studio-lit conversational clip framing with clean 3-word karaoke pill captions and balanced 3.0s cuts.",
        "spring": "damping: 16, stiffness: 145, mass: 0.95",
        "backdrop": "Warm studio charcoal (#141418) with soft amber key light.",
        "graphics": "Speaker/topic lower-third badge, subtle waveform/accent bar, and readable pill captions.",
        "scenes": [
            "Scene 1 (Hook, 2.6s): Speaker/subject intro with topic pill.",
            "Scene 2 (Key Takeaway, 3.2s): Highlighted takeaway card beside subject.",
            "Scene 3 (Detail/B-Roll, 2.9s): Smooth zoom emphasis.",
            "Scene 4 (Quote Card, 3.3s): Pull-quote summary badge.",
            "Scene 5 (CTA, 3.0s): Follow/save prompt.",
        ],
        "voices": "thomas-uk-podcast, brian-documentary, jenny-us-clear",
        "sfx": "Clean subtle transition pop; low BGM.",
    },
    "indie-founder-log": {
        "vibe": "Authentic build-in-public founder reel with frosted glass cards, emerald (#34D399) highlights, and whip cuts.",
        "spring": "damping: 14, stiffness: 175, mass: 0.85",
        "backdrop": "Cool slate (#0C121E) with mint/emerald ambient glow.",
        "graphics": "Day-counter pill, glassmorphic milestone card, and star/metric counter.",
        "scenes": [
            "Scene 1 (Hook, 1.8s): Founder hook badge + clean subject reveal.",
            "Scene 2 (What I Built, 2.2s): Staggered glass build-log cards.",
            "Scene 3 (Detail Proof, 2.1s): Zoom onto product/UI highlight.",
            "Scene 4 (Traction Metric, 2.4s): Count-up milestone card.",
            "Scene 5 (CTA, 2.3s): Star/follow CTA.",
        ],
        "voices": "guy-us-casual, andrew-creator-warm, neerja-in-expressive",
        "sfx": "UI pop + crisp whip whoosh.",
    },
    "tokyo-night-drift": {
        "vibe": "High-contrast cyber-night magenta (#EC4899) & cyan aesthetic with luminous glow titles and whip transitions.",
        "spring": "damping: 12, stiffness: 205, mass: 0.8",
        "backdrop": "Deep night indigo (#070710) with neon magenta/cyan bokeh glow.",
        "graphics": "Neon geometric accents, glowing borders, and kinetic speed overlays.",
        "scenes": [
            "Scene 1 (Hook, 1.7s): Neon magenta flash + rapid hero reveal.",
            "Scene 2 (Night Specs, 2.0s): Whip-in neon spec cards.",
            "Scene 3 (Macro Reflection, 1.9s): Tight detail crop with neon rim sweep.",
            "Scene 4 (Speed Stat, 2.2s): Glowing counter card.",
            "Scene 5 (CTA, 2.0s): Electric night CTA.",
        ],
        "voices": "aria-us-dynamic, ryan-uk-cinematic, ava-natural-storyteller",
        "sfx": "Riser + fast whip whoosh + sub_drop.",
    },
}


def get_style_blueprint_markdown(slug: str) -> str:
    """Return the detailed LLM prompt script & choreography blueprint for a graphic style."""
    packs = list_style_packs()
    pack = packs.get(slug)
    spec = STYLE_SPECS.get(slug)
    if pack is None or spec is None:
        # Check on-disk markdown fallback
        md_file = Path("prompts/styles") / f"{slug}.md"
        if md_file.is_file():
            return md_file.read_text(encoding="utf-8")
        available = ", ".join(sorted(packs.keys()))
        raise FileNotFoundError(f"Blueprint '{slug}' not found. Available: {available}")

    scenes: List[str] = list(spec["scenes"])  # type: ignore[arg-type]
    voices = str(spec["voices"])
    primary_voice = voices.split(",")[0].strip()

    lines = [
        f"# Graphic Style Prompt Blueprint: {pack.name} (`{slug}`)",
        "",
        f"> **Vibe:** {spec['vibe']}",
        "",
        "## Visual & Motion Tokens",
        f"- **Aspect Ratio:** `{pack.aspect_ratio.value}` @ `{pack.fps} fps`",
        f"- **Caption Graphic Preset:** `{pack.captions.preset}` (font size `{pack.captions.font_size}`, `{pack.captions.words_per_line}` words/line, uppercase=`{pack.captions.uppercase}`)",
        f"- **Color Palette:** Primary `{pack.captions.primary_color}`, Accent `{pack.color_grade.accent_hex}`, Contrast `{pack.color_grade.contrast}`, Saturation `{pack.color_grade.saturation}`, Vignette `{pack.color_grade.vignette}`",
        f"- **Pacing & Transition:** Avg `{pack.pacing.avg_shot_seconds}s` cuts (`{pack.pacing.shot_durations}`), transition=`{pack.pacing.transition}`",
        f"- **Remotion Spring Physics:** `{spec['spring']}`",
        "",
        "## Backdrop & Graphic Elements",
        f"- **Backdrop:** {spec['backdrop']}",
        f"- **On-Screen Graphics:** {spec['graphics']}",
        "",
        "## Multi-Scene Choreography Prompt (LLM Director Script)",
        *[f"- {sc}" for sc in scenes],
        "",
        "## Narration & Sound Design",
        f"- **Recommended Voices:** `{voices}` (TTS speed `{pack.audio.tts_speed}x`)",
        f"- **SFX & BGM Recipe:** {spec['sfx']}",
        "",
        "## Copy-Paste LLM Prompt Template",
        "```text",
        f'Direct a FrameCast Remotion video in the "{pack.name}" ({slug}) graphic style.',
        f"Use {spec['backdrop']}",
        f"Render distinct scenes (Hero Reveal, Feature Callout Split, Macro Detail Zoom, Metric Proof, CTA End-Card) using spring({spec['spring']}).",
        f"Keep spoken narration conversational at ~2.5 words/sec matched to {pack.pacing.shot_durations}, voiced by {primary_voice}.",
        f"Add {spec['sfx']} and subject-aware {pack.captions.preset} kinetic captions inside Reels safe zones.",
        "```",
        "",
    ]
    return "\n".join(lines)


def export_all_blueprints(output_dir: Path = Path("prompts/styles")) -> List[Path]:
    """Write all 20 detailed markdown prompt blueprints to `prompts/styles/*.md`."""
    output_dir.mkdir(parents=True, exist_ok=True)
    written: List[Path] = []
    for slug in sorted(STYLE_SPECS.keys()):
        target = output_dir / f"{slug}.md"
        target.write_text(get_style_blueprint_markdown(slug), encoding="utf-8")
        written.append(target)
    return written


if __name__ == "__main__":
    files = export_all_blueprints()
    print(f"Exported {len(files)} style prompt blueprints.")
    # Also ensure JSON metadata is valid
    _ = json.dumps([p.name for p in files])
