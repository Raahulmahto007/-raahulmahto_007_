"""
LLM Provider Interface

Abstract base class defining the interface for LLM providers.
This enables swapping between different LLM backends (Ollama, llama.cpp, etc.)
without changing the application code.
"""

from abc import ABC, abstractmethod
from typing import AsyncGenerator, Generator, List, Optional, Dict, Any
from dataclasses import dataclass

from ..models.message import Message


@dataclass
class LLMResponse:
    """
    Represents a response from an LLM provider.
    
    Attributes:
        content: The generated text content
        model: Name of the model that generated the response
        usage: Token usage statistics
        metadata: Additional response metadata
    """
    content: str
    model: str
    usage: Dict[str, int] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.usage is None:
            self.usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        if self.metadata is None:
            self.metadata = {}


@dataclass
class LLMConfig:
    """
    Configuration for LLM provider.
    
    Attributes:
        model: Model name/identifier
        temperature: Sampling temperature (0.0 to 2.0)
        max_tokens: Maximum tokens to generate
        timeout: Request timeout in seconds
        base_url: API endpoint URL (for API-based providers)
        additional_kwargs: Provider-specific configuration
    """
    model: str = "llama3.2"
    temperature: float = 0.7
    max_tokens: int = 2048
    timeout: int = 60
    base_url: Optional[str] = None
    additional_kwargs: Dict[str, Any] = None


class LLMProvider(ABC):
    """
    Abstract base class for LLM providers.
    
    All LLM implementations must inherit from this class and implement
    the required methods. This ensures consistent interface across
    different LLM backends.
    
    Example:
        >>> class OllamaProvider(LLMProvider):
        ...     def generate(self, messages):
        ...         # Implementation here
        ...         pass
    """
    
    def __init__(self, config: Optional[LLMConfig] = None):
        """
        Initialize the LLM provider.
        
        Args:
            config: Provider configuration
        """
        self.config = config or LLMConfig()
        self._initialized = False
    
    @abstractmethod
    def initialize(self) -> bool:
        """
        Initialize the provider and validate configuration.
        
        Returns:
            True if initialization successful, False otherwise
            
        Note:
            Implementations should validate configuration, check connectivity,
            and prepare any necessary resources.
        """
        pass
    
    @abstractmethod
    def generate(self, messages: List[Message], 
                 **kwargs) -> LLMResponse:
        """
        Generate a response from the LLM.
        
        Args:
            messages: List of conversation messages
            **kwargs: Additional generation parameters
            
        Returns:
            LLMResponse object containing the generated content
            
        Raises:
            LLMError: If generation fails
        """
        pass
    
    @abstractmethod
    def generate_stream(self, messages: List[Message],
                        **kwargs) -> Generator[str, None, None]:
        """
        Generate a streaming response from the LLM.
        
        Args:
            messages: List of conversation messages
            **kwargs: Additional generation parameters
            
        Yields:
            Chunks of generated text as they become available
            
        Raises:
            LLMError: If generation fails
        """
        pass
    
    @abstractmethod
    async def generate_async(self, messages: List[Message],
                             **kwargs) -> LLMResponse:
        """
        Asynchronously generate a response from the LLM.
        
        Args:
            messages: List of conversation messages
            **kwargs: Additional generation parameters
            
        Returns:
            LLMResponse object containing the generated content
            
        Raises:
            LLMError: If generation fails
        """
        pass
    
    @abstractmethod
    async def generate_stream_async(self, messages: List[Message],
                                    **kwargs) -> AsyncGenerator[str, None]:
        """
        Asynchronously generate a streaming response.
        
        Args:
            messages: List of conversation messages
            **kwargs: Additional generation parameters
            
        Yields:
            Chunks of generated text as they become available
            
        Raises:
            LLMError: If generation fails
        """
        pass
    
    @abstractmethod
    def get_available_models(self) -> List[str]:
        """
        Get list of available models from the provider.
        
        Returns:
            List of model names/identifiers
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the provider is available and functional.
        
        Returns:
            True if provider is available, False otherwise
        """
        pass
    
    def set_config(self, config: LLMConfig) -> None:
        """
        Update provider configuration.
        
        Args:
            config: New configuration
        """
        self.config = config
    
    def get_config(self) -> LLMConfig:
        """
        Get current provider configuration.
        
        Returns:
            Current LLMConfig
        """
        return self.config


class LLMError(Exception):
    """Base exception for LLM-related errors."""
    pass


class LLMConnectionError(LLMError):
    """Exception raised when connection to LLM service fails."""
    pass


class LLMTimeoutError(LLMError):
    """Exception raised when LLM request times out."""
    pass


class LLMRateLimitError(LLMError):
    """Exception raised when rate limit is exceeded."""
    pass
