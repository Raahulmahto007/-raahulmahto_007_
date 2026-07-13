"""
Domain Interfaces Module

Defines abstract interfaces for dependency injection and loose coupling.
"""

from .llm_interface import LLMProvider
from .voice_interface import VoiceProvider
from .vision_interface import VisionProvider

__all__ = [
    "LLMProvider",
    "VoiceProvider",
    "VisionProvider",
]