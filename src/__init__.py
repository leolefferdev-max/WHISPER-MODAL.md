"""
WHISPER-MODAL: AI Content Atomizer Platform
Transform audio/video into optimized social media content
"""

__version__ = "1.0.0"
__author__ = "WHISPER-MODAL Contributors"
__license__ = "MIT"

from .whisper_modal import WhisperTranscriber, split_audio_into_segments
from .content_atomizer import (
    ContentPlatform,
    AtomizedContent,
    atomize_content,
    generate_content_for_platform,
    extract_key_moments
)

__all__ = [
    "WhisperTranscriber",
    "split_audio_into_segments",
    "ContentPlatform",
    "AtomizedContent",
    "atomize_content",
    "generate_content_for_platform",
    "extract_key_moments",
]
