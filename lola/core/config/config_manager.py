"""
Configuration Manager

Handles loading, saving, and managing application configuration.
Provides a singleton interface for global configuration access.
"""

import threading
from pathlib import Path
from typing import Optional
from .app_config import AppConfig, Paths


class ConfigManager:
    """
    Centralized configuration manager for LOLA.
    
    Provides thread-safe access to application configuration with
    automatic loading and saving capabilities.
    
    This class follows the Singleton pattern to ensure consistent
    configuration state across the application.
    
    Attributes:
        config: Current application configuration
        config_path: Path to the configuration file
        
    Example:
        >>> config_manager = ConfigManager.get_instance()
        >>> config = config_manager.config
        >>> print(config.llm.model)
        'llama3.2'
    """
    
    _instance: Optional["ConfigManager"] = None
    _lock = threading.Lock()
    
    def __new__(cls) -> "ConfigManager":
        """Create or return the singleton instance."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize the configuration manager."""
        if self._initialized:
            return
        
        self._config: Optional[AppConfig] = None
        self._config_path: Path = Paths.get_config_file()
        self._lock = threading.RLock()
        self._initialized = True
    
    @classmethod
    def get_instance(cls) -> "ConfigManager":
        """
        Get the singleton instance of ConfigManager.
        
        Returns:
            ConfigManager instance
        """
        return cls()
    
    @property
    def config(self) -> AppConfig:
        """
        Get the current application configuration.
        
        Returns:
            AppConfig instance
            
        Raises:
            RuntimeError: If configuration hasn't been loaded
        """
        if self._config is None:
            raise RuntimeError("Configuration not loaded. Call load() first.")
        return self._config
    
    @property
    def config_path(self) -> Path:
        """Get the path to the configuration file."""
        return self._config_path
    
    def load(self, config_path: Optional[Path] = None) -> AppConfig:
        """
        Load configuration from file.
        
        Args:
            config_path: Optional custom path to configuration file.
                        Uses default path if not specified.
        
        Returns:
            Loaded AppConfig instance
            
        Note:
            Creates a default configuration if file doesn't exist.
        """
        with self._lock:
            path = config_path or self._config_path
            self._config = AppConfig.from_file(path)
            
            # Save default config if it didn't exist
            if not path.exists():
                self.save()
            
            return self._config
    
    def save(self, config_path: Optional[Path] = None) -> None:
        """
        Save current configuration to file.
        
        Args:
            config_path: Optional custom path to save configuration.
                        Uses default path if not specified.
        """
        with self._lock:
            if self._config is None:
                raise RuntimeError("No configuration to save. Call load() first.")
            
            path = config_path or self._config_path
            self._config.save_to_file(path)
    
    def reload(self) -> AppConfig:
        """
        Reload configuration from file.
        
        Returns:
            Reloaded AppConfig instance
        """
        return self.load()
    
    def update(self, **kwargs) -> None:
        """
        Update configuration values.
        
        Args:
            **kwargs: Configuration parameters to update
            
        Example:
            >>> config_manager.update(debug=True, log_level="DEBUG")
        """
        with self._lock:
            if self._config is None:
                raise RuntimeError("No configuration loaded. Call load() first.")
            self._config.update(**kwargs)
    
    def get(self, key: str, default=None):
        """
        Get a configuration value by dot-notation key.
        
        Args:
            key: Dot-notation key (e.g., 'llm.model')
            default: Default value if key doesn't exist
            
        Returns:
            Configuration value or default
        """
        with self._lock:
            if self._config is None:
                return default
            return self._config.get(key, default)
    
    def reset_to_defaults(self) -> AppConfig:
        """
        Reset configuration to default values.
        
        Returns:
            New default AppConfig instance
        """
        with self._lock:
            self._config = AppConfig()
            return self._config
    
    def validate(self) -> bool:
        """
        Validate current configuration.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        with self._lock:
            if self._config is None:
                return False
            
            # Validate critical settings
            try:
                # Check LLM configuration
                if not self._config.llm.base_url:
                    return False
                
                # Check memory database path
                if not self._config.memory.database_path:
                    return False
                
                return True
            except Exception:
                return False
