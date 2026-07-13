"""
Ollama Provider

Implementation of LLM provider for Ollama local LLM server.
Ollama enables running various open-source LLMs locally.
"""

import requests
from typing import List, Generator, AsyncGenerator, Optional, Dict, Any
from dataclasses import dataclass
import asyncio
import json as json_lib

from ...domain.interfaces.llm_interface import (
    LLMProvider, 
    LLMConfig, 
    LLMResponse,
    LLMError,
    LLMConnectionError,
    LLMTimeoutError,
)
from ...domain.models.message import Message


@dataclass
class OllamaConfig(LLMConfig):
    """Extended configuration for Ollama provider."""
    base_url: str = "http://localhost:11434"
    stream: bool = True
    keep_alive: str = "5m"
    num_ctx: int = 4096


class OllamaProvider(LLMProvider):
    """
    Ollama LLM provider implementation.
    
    Connects to a local Ollama server to run open-source LLMs.
    Supports streaming, async operations, and model management.
    
    Example:
        >>> config = OllamaConfig(model="llama3.2", base_url="http://localhost:11434")
        >>> provider = OllamaProvider(config)
        >>> if provider.initialize():
        ...     response = provider.generate([Message.user("Hello!")])
        ...     print(response.content)
    """
    
    def __init__(self, config: Optional[OllamaConfig] = None):
        """
        Initialize Ollama provider.
        
        Args:
            config: Ollama-specific configuration
        """
        self.config = config or OllamaConfig()
        self._session = requests.Session()
        self._available_models: List[str] = []
    
    def initialize(self) -> bool:
        """
        Initialize connection to Ollama server.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Test connection by getting available models
            self._available_models = self._fetch_models()
            self._initialized = len(self._available_models) > 0 or True  # Allow empty list if server is up
            return self._initialized
        except Exception as e:
            self._initialized = False
            return False
    
    def _fetch_models(self) -> List[str]:
        """
        Fetch available models from Ollama server.
        
        Returns:
            List of model names
        """
        try:
            response = self._session.get(
                f"{self.config.base_url}/api/tags",
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except Exception:
            return []
    
    def generate(self, messages: List[Message], **kwargs) -> LLMResponse:
        """
        Generate a response using Ollama.
        
        Args:
            messages: List of conversation messages
            **kwargs: Additional generation parameters
            
        Returns:
            LLMResponse with generated content
            
        Raises:
            LLMConnectionError: If connection to Ollama fails
            LLMTimeoutError: If request times out
        """
        try:
            payload = self._build_payload(messages, stream=False, **kwargs)
            
            response = self._session.post(
                f"{self.config.base_url}/api/chat",
                json=payload,
                timeout=self.config.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            
            return LLMResponse(
                content=result.get("message", {}).get("content", ""),
                model=result.get("model", self.config.model),
                usage={
                    "prompt_tokens": result.get("prompt_eval_count", 0),
                    "completion_tokens": result.get("eval_count", 0),
                    "total_tokens": (
                        result.get("prompt_eval_count", 0) + 
                        result.get("eval_count", 0)
                    ),
                },
                metadata={"done": result.get("done", True)}
            )
            
        except requests.exceptions.ConnectionError as e:
            raise LLMConnectionError(f"Cannot connect to Ollama: {e}")
        except requests.exceptions.Timeout as e:
            raise LLMTimeoutError(f"Ollama request timed out: {e}")
        except Exception as e:
            raise LLMError(f"Ollama generation failed: {e}")
    
    def generate_stream(self, messages: List[Message], 
                        **kwargs) -> Generator[str, None, None]:
        """
        Generate a streaming response using Ollama.
        
        Args:
            messages: List of conversation messages
            **kwargs: Additional generation parameters
            
        Yields:
            Chunks of generated text
        """
        try:
            payload = self._build_payload(messages, stream=True, **kwargs)
            
            response = self._session.post(
                f"{self.config.base_url}/api/chat",
                json=payload,
                timeout=self.config.timeout,
                stream=True
            )
            response.raise_for_status()
            
            for line in response.iter_lines():
                if line:
                    try:
                        data = json_lib.loads(line.decode('utf-8'))
                        if "message" in data:
                            content = data["message"].get("content", "")
                            if content:
                                yield content
                    except json_lib.JSONDecodeError:
                        continue
                        
        except Exception as e:
            raise LLMError(f"Ollama streaming failed: {e}")
    
    async def generate_async(self, messages: List[Message],
                             **kwargs) -> LLMResponse:
        """
        Asynchronously generate a response using Ollama.
        
        Args:
            messages: List of conversation messages
            **kwargs: Additional generation parameters
            
        Returns:
            LLMResponse with generated content
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, 
            lambda: self.generate(messages, **kwargs)
        )
    
    async def generate_stream_async(self, messages: List[Message],
                                    **kwargs) -> AsyncGenerator[str, None]:
        """
        Asynchronously generate a streaming response.
        
        Args:
            messages: List of conversation messages
            **kwargs: Additional generation parameters
            
        Yields:
            Chunks of generated text
        """
        loop = asyncio.get_event_loop()
        
        # Run synchronous generator in executor
        def generate_sync():
            return list(self.generate_stream(messages, **kwargs))
        
        chunks = await loop.run_in_executor(None, generate_sync)
        for chunk in chunks:
            yield chunk
    
    def get_available_models(self) -> List[str]:
        """
        Get list of available Ollama models.
        
        Returns:
            List of model names
        """
        if not self._available_models:
            self._available_models = self._fetch_models()
        return self._available_models
    
    def is_available(self) -> bool:
        """
        Check if Ollama server is available.
        
        Returns:
            True if server is reachable, False otherwise
        """
        try:
            response = self._session.get(
                f"{self.config.base_url}/api/tags",
                timeout=5
            )
            return response.status_code == 200
        except Exception:
            return False
    
    def _build_payload(self, messages: List[Message], 
                       stream: bool = False,
                       **kwargs) -> Dict[str, Any]:
        """
        Build request payload for Ollama API.
        
        Args:
            messages: List of conversation messages
            stream: Whether to enable streaming
            **kwargs: Additional parameters
            
        Returns:
            Dictionary payload for API request
        """
        # Convert Message objects to Ollama format
        ollama_messages = []
        for msg in messages:
            ollama_messages.append({
                "role": msg.role.value,
                "content": msg.content
            })
        
        # Merge configuration with kwargs
        options = {
            "temperature": kwargs.get("temperature", self.config.temperature),
            "num_predict": kwargs.get("max_tokens", self.config.max_tokens),
            "num_ctx": kwargs.get("num_ctx", self.config.num_ctx),
        }
        
        # Add any additional options from kwargs
        if "options" in kwargs:
            options.update(kwargs["options"])
        
        payload = {
            "model": kwargs.get("model", self.config.model),
            "messages": ollama_messages,
            "stream": stream,
            "keep_alive": self.config.keep_alive,
            "options": options,
        }
        
        return payload
    
    def pull_model(self, model_name: str) -> bool:
        """
        Pull/download a model from Ollama library.
        
        Args:
            model_name: Name of the model to pull
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = self._session.post(
                f"{self.config.base_url}/api/pull",
                json={"name": model_name},
                timeout=300  # Long timeout for downloads
            )
            return response.status_code == 200
        except Exception:
            return False
    
    def delete_model(self, model_name: str) -> bool:
        """
        Delete a local model.
        
        Args:
            model_name: Name of the model to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = self._session.delete(
                f"{self.config.base_url}/api/delete",
                json={"name": model_name}
            )
            return response.status_code == 200
        except Exception:
            return False
