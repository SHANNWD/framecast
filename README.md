<div align="center">

# FrameCast

**Reference-Image Video Director & Viral Style Cloner with Subject-Aware Kinetic Captions**

Turn **1 idea + 1 reference image + any style (preset or reference video)** into a fully directed, voice-synced, captioned Reel/Short — locally with **zero GPU required**, or supercharged with **Claude, Gemini Veo, Fal (Wan/Kling), and ComfyUI**.

[![CI](https://github.com/SHANNWD/framecast/actions/workflows/ci.yml/badge.svg)](https://github.com/SHANNWD/framecast/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

</div>

---

## Why FrameCast?

Most open-source AI short generators either dump generic stock footage (`MoneyPrinterTurbo` / `ShortGPT`) or only burn subtitles onto an existing clip (`ai-video-captions`). **FrameCast** combines **multi-shot reference-image direction** with **viral style cloning**:

1. **Dual-Input Workflow From the Start:**
   - **Idea + Reference Image(s):** Drop a product photo, avatar, or moodboard alongside a 1-sentence idea. Every shot preserves visual continuity with your reference image.
   - **Style Pack or Clone Any Reference Video:** Pick a built-in viral Style Pack (`hormozi-punch`, `cinematic-doc`, `ugc-product-fast`, `neon-tech-reel`, `minimal-editorial`) **OR** upload any `.mp4` Reel/Short — FrameCast extracts its cut rhythm, transition energy, color grade, and caption aesthetic into a portable `.json` Style Pack.
2. **Smart Subject-Aware Kinetic Captions:**
   - Detects faces and salient product regions per shot and automatically places word-synced kinetic captions (`hormozi-pop`, `karaoke-pill`, `neon-glow`, `boxed-highlight`, `minimal-serif`) away from your subject and away from Instagram Reels UI dead zones.
   - Rendered directly via Pillow + FFmpeg (no broken `libass` fontconfig issues on Windows/macOS).
3. **Zero-GPU Local Mode + Pluggable I2V Backends:**
   - Works out-of-the-box on any laptop (`local_motion` 2.5D camera engine + free `edge-tts` + bundled FFmpeg).
   - Ready to plug into **Gemini Veo (`gemini_veo`)**, **Fal.ai Wan/Kling (`fal`)**, or local **ComfyUI (`comfyui`)**, plus **Claude / Gemini / OpenAI / Ollama** for script direction and **`faster-whisper`** for millisecond word alignment.
4. **3 Ways to Run:** Interactive **Web Studio** (`framecast studio`), **CLI** (`framecast create`), and **MCP Server** (`framecast mcp`) for Claude Code, Cursor, and Antigravity.

---

## Quickstart

### 1. Install (with `uv` or `pip`)

```bash
git clone https://github.com/SHANNWD/framecast.git
cd framecast

# Core install (includes bundled FFmpeg, Web Studio, CLI, and Zero-GPU local engine)
uv sync
# Or with pip:
# pip install -e .
```

Optional extras:
```bash
# Add faster-whisper word timestamps, Gemini SDK, and MCP server support
uv sync --extra all
```

### 2. Launch the Interactive Web Studio

```bash
uv run framecast studio
```
Open **http://127.0.0.1:8787** to:
- Enter your **Idea** and drop **Reference Image(s)**
- Pick a **Viral Style Pack** or upload a **Reference Video** to clone its pacing & look
- Edit individual storyboard shots, check Vision QA consistency scores, toggle the **Instagram Reels Safe-Zone HUD**, and export your MP4 + Style Pack JSON.

---

## CLI Usage

```bash
# List built-in Style Packs
framecast styles

# Generate a Reel from an idea + reference image + preset style
framecast create "Launch Reel for a matte-black smart espresso maker" \
  --ref-image ./espresso.png \
  --style ugc-product-fast \
  --out ./espresso_reel.mp4

# Clone the pacing, color grade & caption feel from ANY reference video
framecast create "3 camera tricks for studio product shots" \
  --ref-image ./camera.png \
  --ref-video ./viral_reference.mp4 \
  --out ./cloned_reel.mp4

# Extract and share a standalone Style Pack JSON from any video
framecast extract-style ./viral_reference.mp4 --out ./style_packs/my-viral-style.json
```

---

## MCP Server (Claude Code / Cursor / Antigravity)

FrameCast ships with a built-in MCP server (`framecast-mcp`) exposing:
- `get_style_packs` — list available Style Packs
- `clone_style_from_video` — extract a Style Pack JSON from a reference video
- `plan_storyboard` — direct a multi-shot storyboard from an idea + reference images
- `create_reel` — render a complete captioned MP4 end-to-end

Add to your MCP config:
```json
{
  "mcpServers": {
    "framecast": {
      "command": "framecast-mcp"
    }
  }
}
```

---

## Architecture

```
Idea + Reference Image(s) + StylePack (or Reference Video)
   │
   ├──► Style Extractor (OpenCV cut rhythm + color/accent + pacing curve)
   ├──► Director Agent (Claude / Gemini / OpenAI / Offline Template) ──► Storyboard
   ├──► Audio & Aligner (EdgeTTS / ElevenLabs / OpenAI + Cut SFX + BGM Ducking + Whisper)
   ├──► Visual Backend (Local 2.5D Motion | Gemini Veo | Fal Wan/Kling | ComfyUI)
   └──► Vision QA + Kinetic Compositor (Face/Subject Safe Placement + Color Grade + MP4)
```

---

## Docker

```bash
cp .env.example .env
docker compose up --build
```
Then open **http://127.0.0.1:8787**.

---

## Configuration (`.env`)

FrameCast runs out-of-the-box with **zero API keys**. Add keys in `.env` (see `.env.example`) to enable cloud LLMs, cloud I2V models, or premium voices:

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `ANTHROPIC_API_KEY` / `GEMINI_API_KEY` / `OPENAI_API_KEY` | LLM Storyboard Director | Offline director fallback |
| `FRAMECAST_VISUAL_BACKEND` | `local_motion`, `gemini_veo`, `fal`, `comfyui` | `local_motion` |
| `FRAMECAST_TTS_BACKEND` | `edge`, `openai`, `elevenlabs`, `silent` | `edge` |
| `FRAMECAST_USE_WHISPER` | Enable `faster-whisper` word alignment | `true` |

---

## Contributing & Community Style Packs

Pull requests are welcome — especially new JSON presets in `style_packs/`, new visual generator adapters in `src/framecast/generators/`, and new kinetic caption styles!

## License

MIT © [ShanWD](https://github.com/SHANNWD)
