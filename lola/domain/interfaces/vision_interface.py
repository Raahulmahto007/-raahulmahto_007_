"""
Vision Provider Interface

Abstract base class defining the interface for vision and OCR capabilities.
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from pathlib import Path


@dataclass
class VisionConfig:
    """Configuration for vision provider."""
    ocr_engine: str = "tesseract"
    screenshot_quality: int = 85
    default_language: str = "eng"
    

@dataclass
class OcrResult:
    """Result from OCR processing."""
    text: str
    confidence: float = 1.0
    bounding_boxes: Optional[List[Dict[str, Any]]] = None
    language: Optional[str] = None


@dataclass 
class ScreenRegion:
    """Defines a screen region for capture."""
    x: int
    y: int
    width: int
    height: int


class VisionProvider(ABC):
    """
    Abstract base class for vision providers.
    
    Provides interface for screen capture, OCR, and image analysis.
    """
    
    def __init__(self, config: Optional[VisionConfig] = None):
        """Initialize vision provider with configuration."""
        self.config = config or VisionConfig()
        self._initialized = False
    
    @abstractmethod
    def initialize(self) -> bool:
        """
        Initialize the vision provider.
        
        Returns:
            True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def capture_screen(self, region: Optional[ScreenRegion] = None) -> bytes:
        """
        Capture screenshot of screen or specific region.
        
        Args:
            region: Optional screen region to capture
            
        Returns:
            Image data as bytes
        """
        pass
    
    @abstractmethod
    def capture_screen_to_file(self, output_path: Path,
                               region: Optional[ScreenRegion] = None) -> Path:
        """
        Capture screenshot and save to file.
        
        Args:
            output_path: Where to save the screenshot
            region: Optional screen region to capture
            
        Returns:
            Path to the saved screenshot
        """
        pass
    
    @abstractmethod
    def perform_ocr(self, image_data: bytes, 
                    **kwargs) -> OcrResult:
        """
        Perform OCR on image data.
        
        Args:
            image_data: Image bytes
            **kwargs: Additional OCR parameters
            
        Returns:
            OcrResult with recognized text
        """
        pass
    
    @abstractmethod
    def perform_ocr_on_file(self, image_path: Path,
                            **kwargs) -> OcrResult:
        """
        Perform OCR on image file.
        
        Args:
            image_path: Path to image file
            **kwargs: Additional OCR parameters
            
        Returns:
            OcrResult with recognized text
        """
        pass
    
    @abstractmethod
    def perform_ocr_on_screen(self, region: Optional[ScreenRegion] = None,
                              **kwargs) -> OcrResult:
        """
        Capture screen and perform OCR in one step.
        
        Args:
            region: Optional screen region
            **kwargs: Additional OCR parameters
            
        Returns:
            OcrResult with recognized text
        """
        pass
    
    @abstractmethod
    def get_screen_size(self) -> tuple:
        """
        Get total screen dimensions.
        
        Returns:
            Tuple of (width, height)
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if vision services are available.
        
        Returns:
            True if available, False otherwise
        """
        pass


class VisionError(Exception):
    """Base exception for vision-related errors."""
    pass


class OcrError(VisionError):
    """Raised when OCR processing fails."""
    pass


class ScreenCaptureError(VisionError):
    """Raised when screen capture fails."""
    pass
