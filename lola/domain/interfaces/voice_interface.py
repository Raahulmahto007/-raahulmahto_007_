"""
Voice Provider Interface

Abstract base class defining the interface for voice recognition and synthesis.
"""

from abc import ABC, abstractmethod
from typing import Optional, Callable, Generator
from dataclasses import dataclass
from pathlib import Path


@dataclass
class VoiceConfig:
    """Configuration for voice provider."""
    language: str = "en-US"
    rate: int = 150
    volume: float = 1.0
    voice_id: Optional[str] = None


@dataclass
class SpeechRecognitionResult:
    """Result from speech recognition."""
    text: str
    confidence: float = 1.0
    language: Optional[str] = None
    is_final: bool = True


class VoiceProvider(ABC):
    """
    Abstract base class for voice providers.
    
    Provides interface for both speech-to-text (recognition)
    and text-to-speech (synthesis).
    """
    
    def __init__(self, config: Optional[VoiceConfig] = None):
        """Initialize voice provider with configuration."""
        self.config = config or VoiceConfig()
        self._initialized = False
    
    @abstractmethod
    def initialize(self) -> bool:
        """
        Initialize the voice provider.
        
        Returns:
            True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def recognize_speech(self, audio_data: bytes, 
                         **kwargs) -> SpeechRecognitionResult:
        """
        Convert speech audio to text.
        
        Args:
            audio_data: Raw audio data
            **kwargs: Additional recognition parameters
            
        Returns:
            SpeechRecognitionResult with recognized text
        """
        pass
    
    @abstractmethod
    def recognize_speech_file(self, file_path: Path,
                              **kwargs) -> SpeechRecognitionResult:
        """
        Convert speech from audio file to text.
        
        Args:
            file_path: Path to audio file
            **kwargs: Additional recognition parameters
            
        Returns:
            SpeechRecognitionResult with recognized text
        """
        pass
    
    @abstractmethod
    def recognize_speech_stream(self, audio_generator: Generator[bytes, None, None],
                                **kwargs) -> Generator[SpeechRecognitionResult, None, None]:
        """
        Stream speech recognition for real-time processing.
        
        Args:
            audio_generator: Generator yielding audio chunks
            **kwargs: Additional recognition parameters
            
        Yields:
            SpeechRecognitionResult objects as speech is recognized
        """
        pass
    
    @abstractmethod
    def synthesize_speech(self, text: str, **kwargs) -> bytes:
        """
        Convert text to speech audio.
        
        Args:
            text: Text to synthesize
            **kwargs: Additional synthesis parameters
            
        Returns:
            Audio data as bytes
        """
        pass
    
    @abstractmethod
    def synthesize_speech_to_file(self, text: str, output_path: Path,
                                  **kwargs) -> Path:
        """
        Convert text to speech and save to file.
        
        Args:
            text: Text to synthesize
            output_path: Where to save the audio file
            **kwargs: Additional synthesis parameters
            
        Returns:
            Path to the created audio file
        """
        pass
    
    @abstractmethod
    def get_available_voices(self) -> list:
        """
        Get list of available voices.
        
        Returns:
            List of voice identifiers/names
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if voice services are available.
        
        Returns:
            True if available, False otherwise
        """
        pass
    
    @abstractmethod
    def start_listening(self, callback: Callable[[SpeechRecognitionResult], None],
                        **kwargs) -> None:
        """
        Start continuous listening mode.
        
        Args:
            callback: Function to call when speech is recognized
            **kwargs: Additional listening parameters
        """
        pass
    
    @abstractmethod
    def stop_listening(self) -> None:
        """Stop continuous listening mode."""
        pass


class VoiceError(Exception):
    """Base exception for voice-related errors."""
    pass


class VoiceNotAvailableError(VoiceError):
    """Raised when voice services are not available."""
    pass
