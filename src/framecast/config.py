"""Configuration settings for FrameCast."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LLM Director settings
    anthropic_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    framecast_director_provider: str = "auto"
    framecast_director_model: Optional[str] = None

    # Visual generation backend: local_motion | gemini_veo | fal | comfyui
    framecast_visual_backend: str = "local_motion"
    fal_key: Optional[str] = None
    comfyui_url: str = "http://127.0.0.1:8188"

    # TTS settings: edge | openai | elevenlabs | silent
    framecast_tts_backend: str = "edge"
    framecast_tts_voice: str = "andrew-creator-warm"
    elevenlabs_api_key: Optional[str] = None
    elevenlabs_voice_id: Optional[str] = None

    # SFX & Openverse settings
    framecast_sfx_backend: str = "auto"
    openverse_access_token: Optional[str] = None

    # Transcription & captions
    framecast_use_whisper: bool = True
    framecast_whisper_model: str = "base"

    # Workspace & output directories
    framecast_output_dir: Path = Path("outputs")
    framecast_style_packs_dir: Path = Path("style_packs")


def get_settings() -> Settings:
    """Return a fresh Settings instance."""
    return Settings()
