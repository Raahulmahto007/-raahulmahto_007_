"""
LOLA - Local Offline Learning Assistant

A professional offline desktop AI assistant designed for Windows.
Built with Clean Architecture principles for scalability, maintainability, and security.

Author: LOLA Development Team
Version: 1.0.0
License: Proprietary
"""

__version__ = "1.0.0"
__author__ = "LOLA Development Team"
__description__ = "Local Offline Learning Assistant - Professional Desktop AI"

# Lazy imports to avoid circular dependencies
def __getattr__(name):
    if name == "AppConfig":
        from .core.config.app_config import AppConfig
        return AppConfig
    elif name == "LolaLogger":
        from .core.logging.lola_logger import LolaLogger
        return LolaLogger
    elif name == "Message":
        from .domain.models.message import Message
        return Message
    elif name == "MessageRole":
        from .domain.models.message import MessageRole
        return MessageRole
    elif name == "LLMEngine":
        from .infrastructure.ai.llm_engine import LLMEngine
        return LLMEngine
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "AppConfig",
    "LolaLogger", 
    "Message",
    "MessageRole",
    "LLMEngine",
]