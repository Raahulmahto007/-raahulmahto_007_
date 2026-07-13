"""
Domain Models Module

Contains core business entities and data models.
These models represent the fundamental concepts used throughout LOLA.
"""

from .message import Message, MessageRole
from .conversation import Conversation

__all__ = [
    "Message",
    "MessageRole",
    "Conversation",
]