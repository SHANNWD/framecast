"""Tests for FrameCast data models and StylePack discovery."""

from pathlib import Path

from framecast.models import AspectRatio, list_style_packs, load_style_pack, save_style_pack


def test_list_bundled_style_packs() -> None:
    packs = list_style_packs()
    assert "hormozi-punch" in packs
    assert "cinematic-doc" in packs
    assert "ugc-product-fast" in packs
    assert "neon-tech-reel" in packs
    assert "minimal-editorial" in packs


def test_load_and_save_style_pack_roundtrip(tmp_path: Path) -> None:
    pack = load_style_pack("hormozi-punch")
    out = save_style_pack(pack, tmp_path / "custom.json")
    loaded = load_style_pack(str(out))
    assert loaded.slug == pack.slug
    assert loaded.captions.preset == "hormozi-pop"


def test_aspect_ratio_dimensions() -> None:
    assert AspectRatio.PORTRAIT.dimensions(hd=True) == (1080, 1920)
    assert AspectRatio.PORTRAIT.dimensions(hd=False) == (720, 1280)
    assert AspectRatio.LANDSCAPE.dimensions(hd=True) == (1920, 1080)
    assert AspectRatio.SQUARE.dimensions(hd=False) == (720, 720)
