"""
Voice Transcription Module using OpenAI Whisper API.
=====================================================
This module provides functions to transcribe audio files to text.
Supports various audio formats and handles both file paths and raw bytes.

Owner: Raushan (Team 2)
Version: 1.0.0
"""

import os
import tempfile
from pathlib import Path
from typing import Union

from openai import OpenAI
from config.settings import OPENAI_API_KEY, MAX_AUDIO_SIZE_MB, SUPPORTED_AUDIO_FORMATS


class TranscriptionError(Exception):
    """Custom exception for transcription errors."""
    pass


def validate_audio_file(file_path: str) -> None:
    """
    Validate audio file before transcription.

    Args:
        file_path: Path to the audio file

    Raises:
        TranscriptionError: If file is invalid
    """
    path = Path(file_path)

    if not path.exists():
        raise TranscriptionError(f"File not found: {file_path}")

    if path.suffix.lower() not in SUPPORTED_AUDIO_FORMATS:
        raise TranscriptionError(
            f"Unsupported audio format: {path.suffix}. "
            f"Supported formats: {', '.join(SUPPORTED_AUDIO_FORMATS)}"
        )

    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > MAX_AUDIO_SIZE_MB:
        raise TranscriptionError(
            f"File too large: {size_mb:.1f} MB. Maximum size: {MAX_AUDIO_SIZE_MB} MB"
        )


def transcribe_audio(audio_path: str) -> str:
    """
    Transcribe audio file using OpenAI Whisper API.

    Args:
        audio_path: Path to audio file (.mp3, .wav, .m4a, .webm, .ogg)

    Returns:
        Transcribed text

    Raises:
        TranscriptionError: If transcription fails
    """
    validate_audio_file(audio_path)

    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        with open(audio_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text",
            )
        return transcript.strip()
    except Exception as e:
        raise TranscriptionError(f"Transcription failed: {str(e)}")


def transcribe_bytes(audio_bytes: bytes, filename: str) -> str:
    """
    Transcribe audio from bytes (for Streamlit file_uploader).

    Args:
        audio_bytes: Raw audio file bytes
        filename: Original filename (needed for extension)

    Returns:
        Transcribed text

    Raises:
        TranscriptionError: If transcription fails
    """
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_AUDIO_FORMATS:
        raise TranscriptionError(
            f"Unsupported audio format: {suffix}. "
            f"Supported: {', '.join(SUPPORTED_AUDIO_FORMATS)}"
        )

    size_mb = len(audio_bytes) / (1024 * 1024)
    if size_mb > MAX_AUDIO_SIZE_MB:
        raise TranscriptionError(
            f"File too large: {size_mb:.1f} MB. Maximum: {MAX_AUDIO_SIZE_MB} MB"
        )

    temp_file = None
    try:
        temp_file = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
        temp_file.write(audio_bytes)
        temp_file.close()
        return transcribe_audio(temp_file.name)
    finally:
        if temp_file and os.path.exists(temp_file.name):
            os.unlink(temp_file.name)


def get_audio_duration(audio_path: str) -> float:
    """
    Get estimated duration of audio file in seconds.
    Note: Rough estimate based on file size (~1MB per minute for compressed audio).

    Args:
        audio_path: Path to audio file

    Returns:
        Estimated duration in seconds
    """
    size_mb = Path(audio_path).stat().st_size / (1024 * 1024)
    return size_mb * 60


# Export
__all__ = [
    "transcribe_audio", "transcribe_bytes",
    "validate_audio_file", "get_audio_duration",
    "TranscriptionError",
]
