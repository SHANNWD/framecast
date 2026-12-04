"""Typer + Rich CLI for FrameCast."""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from framecast.config import get_settings
from framecast.models import AspectRatio, ProjectRequest, list_style_packs, save_style_pack
from framecast.pipeline import run_pipeline
from framecast.style_extractor import extract_style_from_video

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
    backend: str = typer.Option("local_motion", "--backend", "-b", help="Visual backend: local_motion | gemini_veo | fal | comfyui."),
    tts: str = typer.Option("edge", "--tts", help="TTS backend: edge | openai | elevenlabs | silent."),
    voice: str = typer.Option("en-US-AndrewNeural", "--voice", help="TTS voice ID."),
    bgm: Optional[Path] = typer.Option(None, "--bgm", help="Optional background music track."),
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
