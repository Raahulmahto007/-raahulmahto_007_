"""
Application Configuration

Defines the main configuration class for LOLA with all settings,
defaults, and configuration management capabilities.
"""

import os
import json
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class LLMConfig:
    """Configuration for Local LLM settings."""
    provider: str = "ollama"
    model: str = "llama3.2"
    base_url: str = "http://localhost:11434"
    temperature: float = 0.7
    max_tokens: int = 2048
    timeout: int = 60
    context_window: int = 4096


@dataclass
class VoiceConfig:
    """Configuration for voice recognition and synthesis."""
    enabled: bool = True
    speech_model: str = "base"
    language: str = "en-US"
    wake_word: str = "Hey Lola"
    sensitivity: float = 0.5
    voice_id: str = "default"
    rate: int = 150
    volume: float = 1.0


@dataclass
class VisionConfig:
    """Configuration for vision and OCR capabilities."""
    enabled: bool = True
    ocr_engine: str = "tesseract"
    screenshot_quality: int = 85
    capture_region: Optional[Dict[str, int]] = None


@dataclass
class MemoryConfig:
    """Configuration for memory and conversation storage."""
    database_path: Optional[Path] = None
    max_context_messages: int = 50
    enable_long_term_memory: bool = True
    retention_days: int = 90
    embedding_model: str = "all-MiniLM-L6-v2"


@dataclass
class SecurityConfig:
    """Security-related configuration settings."""
    encrypt_sensitive_data: bool = True
    require_permission_for_actions: bool = True
    log_security_events: bool = True
    auto_lock_timeout: int = 300  # seconds


@dataclass
class UIConfig:
    """User interface configuration settings."""
    theme: str = "dark"
    language: str = "en"
    show_notifications: bool = True
    minimize_to_tray: bool = True
    start_on_boot: bool = False
    window_width: int = 1200
    window_height: int = 800


@dataclass
class AutomationConfig:
    """Desktop automation configuration."""
    mouse_speed: float = 0.5
    keyboard_delay: float = 0.05
    confirm_destructive_actions: bool = True
    allowed_applications: list = field(default_factory=list)


@dataclass
class AppConfig:
    """
    Main application configuration class.
    
    Centralizes all configuration options for LOLA.
    Supports loading from file, environment variables, and runtime updates.
    
    Attributes:
        app_name: Application name
        version: Current version string
        debug: Debug mode flag
        llm: LLM-specific configuration
        voice: Voice recognition/synthesis configuration
        vision: Vision and OCR configuration
        memory: Memory system configuration
        security: Security settings
        ui: User interface settings
        automation: Desktop automation settings
    """
    
    app_name: str = "LOLA"
    version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"
    
    llm: LLMConfig = field(default_factory=LLMConfig)
    voice: VoiceConfig = field(default_factory=VoiceConfig)
    vision: VisionConfig = field(default_factory=VisionConfig)
    memory: MemoryConfig = field(default_factory=MemoryConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    automation: AutomationConfig = field(default_factory=AutomationConfig)
    
    def __post_init__(self):
        """Initialize default paths after dataclass initialization."""
        if self.memory.database_path is None:
            self.memory.database_path = Paths.get_data_dir() / "memory.db"
    
    @classmethod
    def from_file(cls, config_path: Path) -> "AppConfig":
        """
        Load configuration from a JSON file.
        
        Args:
            config_path: Path to the configuration file
            
        Returns:
            AppConfig instance loaded from file
        """
        if not config_path.exists():
            return cls()
        
        with open(config_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return cls.from_dict(data)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AppConfig":
        """
        Create AppConfig from a dictionary.
        
        Args:
            data: Configuration dictionary
            
        Returns:
            AppConfig instance
        """
        config = cls()
        
        # Handle nested configurations
        if 'llm' in data:
            config.llm = LLMConfig(**data['llm'])
        if 'voice' in data:
            config.voice = VoiceConfig(**data['voice'])
        if 'vision' in data:
            config.vision = VisionConfig(**data['vision'])
        if 'memory' in data:
            if 'database_path' in data['memory']:
                data['memory']['database_path'] = Path(data['memory']['database_path'])
            config.memory = MemoryConfig(**data['memory'])
        if 'security' in data:
            config.security = SecurityConfig(**data['security'])
        if 'ui' in data:
            config.ui = UIConfig(**data['ui'])
        if 'automation' in data:
            config.automation = AutomationConfig(**data['automation'])
        
        # Handle top-level attributes
        for key in ['app_name', 'version', 'debug', 'log_level']:
            if key in data:
                setattr(config, key, data[key])
        
        return config
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert configuration to dictionary format.
        
        Returns:
            Dictionary representation of configuration
        """
        return asdict(self)
    
    def save_to_file(self, config_path: Path) -> None:
        """
        Save configuration to a JSON file.
        
        Args:
            config_path: Path where to save the configuration
        """
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = self.to_dict()
        
        # Convert Path objects to strings for JSON serialization
        if 'memory' in data and 'database_path' in data['memory']:
            if data['memory']['database_path']:
                data['memory']['database_path'] = str(data['memory']['database_path'])
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def update(self, **kwargs) -> None:
        """
        Update configuration values at runtime.
        
        Args:
            **kwargs: Configuration parameters to update
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value by dot-notation key.
        
        Args:
            key: Dot-notation key (e.g., 'llm.model')
            default: Default value if key doesn't exist
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self
        
        for k in keys:
            if hasattr(value, k):
                value = getattr(value, k)
            else:
                return default
        
        return value


class Paths:
    """
    Manages application paths and directories.
    
    Provides centralized path management for all LOLA directories
    and ensures they exist when accessed.
    """
    
    _base_dir: Optional[Path] = None
    
    @classmethod
    def get_base_dir(cls) -> Path:
        """Get the base application directory."""
        if cls._base_dir is None:
            # Use APPDATA on Windows, ~/.lola on Unix-like systems
            if os.name == 'nt':
                cls._base_dir = Path(os.environ.get('APPDATA', '')) / 'LOLA'
            else:
                cls._base_dir = Path.home() / '.lola'
        
        cls._base_dir.mkdir(parents=True, exist_ok=True)
        return cls._base_dir
    
    @classmethod
    def get_config_dir(cls) -> Path:
        """Get the configuration directory."""
        config_dir = cls.get_base_dir() / 'config'
        config_dir.mkdir(parents=True, exist_ok=True)
        return config_dir
    
    @classmethod
    def get_data_dir(cls) -> Path:
        """Get the data storage directory."""
        data_dir = cls.get_base_dir() / 'data'
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir
    
    @classmethod
    def get_cache_dir(cls) -> Path:
        """Get the cache directory."""
        cache_dir = cls.get_base_dir() / 'cache'
        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir
    
    @classmethod
    def get_logs_dir(cls) -> Path:
        """Get the logs directory."""
        logs_dir = cls.get_base_dir() / 'logs'
        logs_dir.mkdir(parents=True, exist_ok=True)
        return logs_dir
    
    @classmethod
    def get_models_dir(cls) -> Path:
        """Get the local models directory."""
        models_dir = cls.get_base_dir() / 'models'
        models_dir.mkdir(parents=True, exist_ok=True)
        return models_dir
    
    @classmethod
    def get_plugins_dir(cls) -> Path:
        """Get the plugins directory."""
        plugins_dir = cls.get_base_dir() / 'plugins'
        plugins_dir.mkdir(parents=True, exist_ok=True)
        return plugins_dir
    
    @classmethod
    def get_temp_dir(cls) -> Path:
        """Get the temporary files directory."""
        temp_dir = cls.get_base_dir() / 'temp'
        temp_dir.mkdir(parents=True, exist_ok=True)
        return temp_dir
    
    @classmethod
    def get_config_file(cls) -> Path:
        """Get the path to the main configuration file."""
        return cls.get_config_dir() / 'config.json'
