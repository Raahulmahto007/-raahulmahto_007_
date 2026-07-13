"""
LLM Engine

Central engine for managing LLM interactions with support for
multiple providers, conversation management, and response handling.
"""

from typing import List, Optional, Generator, AsyncGenerator
from pathlib import Path

from ...domain.models.message import Message, MessageRole
from ...domain.models.conversation import Conversation
from ...domain.interfaces.llm_interface import (
    LLMProvider,
    LLMResponse,
    LLMConfig,
)
from .ollama_provider import OllamaProvider, OllamaConfig


class LLMEngine:
    """
    Central engine for LLM interactions.
    
    Manages provider selection, conversation context, and response streaming.
    Provides a unified interface for all LLM operations regardless of backend.
    
    Attributes:
        provider: Current LLM provider instance
        conversation: Active conversation object
        
    Example:
        >>> engine = LLMEngine()
        >>> if engine.initialize():
        ...     response = engine.chat("Hello, how are you?")
        ...     print(response)
    """
    
    def __init__(self, provider: Optional[LLMProvider] = None,
                 config_path: Optional[Path] = None):
        """
        Initialize the LLM engine.
        
        Args:
            provider: Optional LLM provider instance. If None, uses Ollama.
            config_path: Optional path to configuration file
        """
        self._provider: Optional[LLMProvider] = provider
        self._conversation: Optional[Conversation] = None
        self._system_prompt: Optional[str] = None
        self._config_path = config_path
        self._initialized = False
    
    def initialize(self, provider: Optional[str] = "ollama",
                   **kwargs) -> bool:
        """
        Initialize the LLM engine with a provider.
        
        Args:
            provider: Provider name ("ollama" currently supported)
            **kwargs: Provider-specific configuration
            
        Returns:
            True if initialization successful
        """
        try:
            if provider == "ollama":
                config = OllamaConfig(**kwargs)
                self._provider = OllamaProvider(config)
            else:
                raise ValueError(f"Unknown provider: {provider}")
            
            self._initialized = self._provider.initialize()
            return self._initialized
            
        except Exception as e:
            self._initialized = False
            return False
    
    @property
    def is_initialized(self) -> bool:
        """Check if engine is initialized."""
        return self._initialized and self._provider is not None
    
    @property
    def provider(self) -> Optional[LLMProvider]:
        """Get current LLM provider."""
        return self._provider
    
    @property
    def conversation(self) -> Optional[Conversation]:
        """Get current conversation."""
        return self._conversation
    
    def set_system_prompt(self, prompt: str) -> None:
        """
        Set system prompt for AI behavior.
        
        Args:
            prompt: System instruction text
        """
        self._system_prompt = prompt
    
    def start_conversation(self, title: str = "New Conversation") -> Conversation:
        """
        Start a new conversation session.
        
        Args:
            title: Optional title for the conversation
            
        Returns:
            New Conversation instance
        """
        self._conversation = Conversation(title=title)
        
        # Add system prompt if set
        if self._system_prompt:
            self._conversation.add_message(
                Message.system(self._system_prompt)
            )
        
        return self._conversation
    
    def end_conversation(self) -> None:
        """End the current conversation."""
        self._conversation = None
    
    def chat(self, message: str, 
             **kwargs) -> str:
        """
        Send a message and get a response.
        
        Args:
            message: User message text
            **kwargs: Additional generation parameters
            
        Returns:
            AI response text
            
        Raises:
            RuntimeError: If engine not initialized or no active conversation
        """
        if not self.is_initialized:
            raise RuntimeError("LLM Engine not initialized")
        
        if self._conversation is None:
            self.start_conversation()
        
        # Add user message
        self._conversation.add_user_message(message)
        
        # Get messages for context
        messages = self._get_context_messages()
        
        # Generate response
        response = self._provider.generate(messages, **kwargs)
        
        # Add assistant response to conversation
        self._conversation.add_assistant_message(response.content)
        
        return response.content
    
    def chat_stream(self, message: str,
                    **kwargs) -> Generator[str, None, None]:
        """
        Send a message and stream the response.
        
        Args:
            message: User message text
            **kwargs: Additional generation parameters
            
        Yields:
            Chunks of AI response text
        """
        if not self.is_initialized:
            raise RuntimeError("LLM Engine not initialized")
        
        if self._conversation is None:
            self.start_conversation()
        
        # Add user message
        self._conversation.add_user_message(message)
        
        # Get messages for context
        messages = self._get_context_messages()
        
        # Stream response
        full_response = []
        for chunk in self._provider.generate_stream(messages, **kwargs):
            full_response.append(chunk)
            yield chunk
        
        # Add complete response to conversation
        self._conversation.add_assistant_message("".join(full_response))
    
    async def chat_async(self, message: str,
                         **kwargs) -> str:
        """
        Asynchronously send a message and get a response.
        
        Args:
            message: User message text
            **kwargs: Additional generation parameters
            
        Returns:
            AI response text
        """
        if not self.is_initialized:
            raise RuntimeError("LLM Engine not initialized")
        
        if self._conversation is None:
            self.start_conversation()
        
        # Add user message
        self._conversation.add_user_message(message)
        
        # Get messages for context
        messages = self._get_context_messages()
        
        # Generate response
        response = await self._provider.generate_async(messages, **kwargs)
        
        # Add assistant response to conversation
        self._conversation.add_assistant_message(response.content)
        
        return response.content
    
    async def chat_stream_async(self, message: str,
                                **kwargs) -> AsyncGenerator[str, None]:
        """
        Asynchronously send a message and stream the response.
        
        Args:
            message: User message text
            **kwargs: Additional generation parameters
            
        Yields:
            Chunks of AI response text
        """
        if not self.is_initialized:
            raise RuntimeError("LLM Engine not initialized")
        
        if self._conversation is None:
            self.start_conversation()
        
        # Add user message
        self._conversation.add_user_message(message)
        
        # Get messages for context
        messages = self._get_context_messages()
        
        # Stream response
        full_response = []
        async for chunk in self._provider.generate_stream_async(messages, **kwargs):
            full_response.append(chunk)
            yield chunk
        
        # Add complete response to conversation
        self._conversation.add_assistant_message("".join(full_response))
    
    def _get_context_messages(self) -> List[Message]:
        """
        Get messages for LLM context with proper limits.
        
        Returns:
            List of messages within context window
        """
        if not self._conversation:
            return []
        
        messages = self._conversation.messages.copy()
        
        # Apply system prompt if set and not already in messages
        if self._system_prompt:
            has_system = any(m.role == MessageRole.SYSTEM for m in messages)
            if not has_system:
                messages.insert(0, Message.system(self._system_prompt))
        
        # Limit context to last N messages (excluding system)
        # This prevents exceeding model context window
        system_messages = [m for m in messages if m.role == MessageRole.SYSTEM]
        other_messages = [m for m in messages if m.role != MessageRole.SYSTEM]
        
        # Keep last 20 non-system messages by default
        max_messages = 20
        if len(other_messages) > max_messages:
            other_messages = other_messages[-max_messages:]
        
        return system_messages + other_messages
    
    def get_available_models(self) -> List[str]:
        """
        Get list of available models from current provider.
        
        Returns:
            List of model names
        """
        if not self._provider:
            return []
        return self._provider.get_available_models()
    
    def switch_model(self, model_name: str) -> bool:
        """
        Switch to a different model.
        
        Args:
            model_name: Name of the model to use
            
        Returns:
            True if successful
        """
        if not self._provider:
            return False
        
        config = self._provider.get_config()
        config.model = model_name
        self._provider.set_config(config)
        return True
    
    def clear_context(self) -> None:
        """Clear current conversation context."""
        if self._conversation:
            self._conversation.clear_messages()
            
            # Re-add system prompt if set
            if self._system_prompt:
                self._conversation.add_message(
                    Message.system(self._system_prompt)
                )
