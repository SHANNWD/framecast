"""Typer + Rich CLI for FrameCast."""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from framecast.blueprints import get_style_blueprint_markdown
from framecast.config import get_settings
from framecast.models import AspectRatio, ProjectRequest, list_style_packs, save_style_pack
from framecast.pipeline import run_pipeline
from framecast.sfx import search_openverse_audio
from framecast.style_extractor import extract_style_from_video
from framecast.voices import list_narration_voices

app = typer.Typer(
    name="framecast",
    help="FrameCast: Reference-Image Video Director & Viral Style Cloner.",
    no_args_is_help=True,
)
console = Console()


@app.command("styles")
def list_styles() -> None:
    """List all available built-in and local StylePacks."""
    cfg = get_settings()
    packs = list_style_packs(cfg.framecast_style_packs_dir)
    table = Table(title="FrameCast Style Packs")
    table.add_column("Slug", style="cyan", no_wrap=True)
    table.add_column("Name", style="bold")
    table.add_column("Captions", style="yellow")
    table.add_column("Avg Cut", justify="right")
    table.add_column("Description")

    for slug, pack in packs.items():
        table.add_row(
            slug,
            pack.name,
            pack.captions.preset,
            f"{pack.pacing.avg_shot_seconds:.1f}s",
            pack.description,
        )
    console.print(table)


@app.command("blueprint")
def show_blueprint(
    style: str = typer.Argument(..., help="StylePack slug (e.g. glassmorphism-saas, hormozi-punch)."),
) -> None:
    """Print the full LLM graphic prompt script & Remotion choreography blueprint for a style."""
    md = get_style_blueprint_markdown(style)
    console.print(md)


@app.command("voices")
def list_voices() -> None:
    """List all 20 curated natural human narration voice profiles."""
    table = Table(title="FrameCast Natural Narration Voices (20 Profiles)")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Name", style="bold")
    table.add_column("Accent", justify="center")
    table.add_column("Tone", style="yellow")
    table.add_column("Recommended For")

    for v in list_narration_voices():
        table.add_row(v.id, v.name, v.accent, v.tone, v.recommended_for)
    console.print(table)


@app.command("sfx-search")
def sfx_search(
    query: str = typer.Argument(..., help="Keywords to search on Openverse Audio API."),
    category: str = typer.Option("sound_effect", "--category", "-c", help="sound_effect | music"),
    limit: int = typer.Option(8, "--limit", "-n", help="Max results."),
) -> None:
    """Search commercial-safe sound effects & music via the Openverse API."""
    cfg = get_settings()
    items = search_openverse_audio(
        query=query,
        category=category,
        limit=limit,
        token=cfg.openverse_access_token,
    )
    table = Table(title=f"Openverse Audio Results: '{query}'")
    table.add_column("Title", style="bold")
    table.add_column("Creator")
    table.add_column("License", style="green")
    table.add_column("Source", style="cyan")
    for item in items:
        table.add_row(item["title"], item["creator"], item["license"], item["source"])
    console.print(table)


@app.command("extract-style")
def extract_style(
    video: Path = typer.Argument(..., exists=True, help="Reference video (.mp4/.mov) to clone."),
    out: Path = typer.Option(Path("style_packs/cloned-style.json"), "--out", "-o", help="Output StylePack JSON path."),
    name: Optional[str] = typer.Option(None, "--name", "-n", help="Custom StylePack display name."),
) -> None:
    """Analyze a reference video and export a shareable StylePack JSON."""
    with console.status(f"Analyzing {video.name}..."):
        pack = extract_style_from_video(video, name=name)
        saved = save_style_pack(pack, out)

    console.print(f"[green]Extracted StylePack:[/green] [bold]{pack.name}[/bold] -> {saved}")
    console.print(
        f"  Aspect: {pack.aspect_ratio.value} | Avg cut: {pack.pacing.avg_shot_seconds:.2f}s | "
        f"Caption preset: {pack.captions.preset} | Accent: {pack.color_grade.accent_hex}"
    )


@app.command("create")
def create_video(
    idea: str = typer.Argument(..., help="Your video idea, topic, or hook."),
    ref_image: List[Path] = typer.Option([], "--ref-image", "-i", help="Reference image(s) for visual continuity."),
    ref_video: Optional[Path] = typer.Option(None, "--ref-video", "-v", help="Reference video to clone pacing & style from."),
    style: str = typer.Option("hormozi-punch", "--style", "-s", help="StylePack slug or path to JSON."),
    out: Optional[Path] = typer.Option(None, "--out", "-o", help="Output MP4 path."),
    duration: Optional[float] = typer.Option(None, "--duration", "-d", help="Target duration in seconds."),
    aspect: Optional[AspectRatio] = typer.Option(None, "--aspect", "-a", help="Override aspect ratio (9:16, 16:9, 1:1)."),
    backend: str = typer.Option("auto", "--backend", "-b", help="Visual backend: auto (remotion if ready) | remotion | local_motion | gemini_veo | fal | comfyui."),
    tts: str = typer.Option("edge", "--tts", help="TTS backend: edge | openai | elevenlabs | silent."),
    voice: str = typer.Option("andrew-creator-warm", "--voice", help="Narration voice profile ID or Edge voice name."),
    sfx: str = typer.Option("auto", "--sfx", help="SFX backend: auto (earshot->openverse->procedural) | earshot | openverse | procedural | none."),
    auto_bgm: bool = typer.Option(False, "--auto-bgm", help="Auto-fetch matching CC background music via Openverse API."),
    bgm: Optional[Path] = typer.Option(None, "--bgm", help="Optional custom background music track."),
    safe_zone_hud: bool = typer.Option(False, "--safe-zone-hud", help="Burn Reels UI safe-zone preview overlay."),
    hd: bool = typer.Option(False, "--hd", help="Render full 1080p HD instead of fast 720p."),
) -> None:
    """Generate a captioned multi-shot video from an idea, reference image(s), and style."""
    req = ProjectRequest(
        idea=idea,
        reference_images=[str(p) for p in ref_image],
        reference_video=str(ref_video) if ref_video else None,
        style_pack=style,
        aspect_ratio=aspect,
        target_duration=duration,
        visual_backend=backend,
        tts_backend=tts,
        tts_voice=voice,
        sfx_backend=sfx,
        auto_bgm=auto_bgm,
        bgm_path=str(bgm) if bgm else None,
        safe_zone_hud=safe_zone_hud,
        hd=hd,
    )

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task_id = progress.add_task("Starting FrameCast...", total=100)

        def on_progress(msg: str, pct: int) -> None:
            progress.update(task_id, description=f"[{pct}%] {msg}", completed=pct)

        result = run_pipeline(req, output_path=out, on_progress=on_progress)

    console.print(f"\n[bold green]Video ready:[/bold green] {result.output_video}")
    console.print(f"  Job ID: {result.job_id} | Style: {result.style_pack.name} ({result.style_pack.captions.preset})")
    console.print(f"  Storyboard: {result.storyboard_path}")


@app.command("studio")
def launch_studio(
    host: str = typer.Option("127.0.0.1", "--host", help="Bind host."),
    port: int = typer.Option(8787, "--port", "-p", help="Bind port."),
) -> None:
    """Launch the interactive FrameCast Web Studio."""
    import uvicorn

    console.print(f"[bold cyan]FrameCast Studio[/bold cyan] running at http://{host}:{port}")
    uvicorn.run("framecast.web.app:app", host=host, port=port, reload=False)


@app.command("mcp")
def run_mcp() -> None:
    """Start the FrameCast MCP server (stdio) for Claude Code, Cursor, and Antigravity."""
    from framecast.mcp_server import main as mcp_main

    mcp_main()


if __name__ == "__main__":
    app()
