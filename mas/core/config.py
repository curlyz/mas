"""Configuration management for MAS CLI."""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import click
from pydantic import BaseModel, Field


class MasConfig(BaseModel):
    """MAS CLI configuration."""
    
    debug: bool = Field(default=False, description="Enable debug mode")
    verbose: bool = Field(default=False, description="Enable verbose output")
    config_dir: Path = Field(default_factory=lambda: Path.home() / ".mas")
    data_dir: Path = Field(default_factory=lambda: Path.home() / ".mas" / "data")
    
    class Config:
        """Pydantic config."""
        
        arbitrary_types_allowed = True


class ConfigManager:
    """Manages MAS CLI configuration."""
    
    def __init__(self, config_path: Optional[Path] = None) -> None:
        """Initialize config manager."""
        self.config_path = config_path or Path.home() / ".mas" / "config.toml"
        self._config: Optional[MasConfig] = None
    
    @property
    def config(self) -> MasConfig:
        """Get current configuration."""
        if self._config is None:
            self._config = self.load()
        return self._config
    
    def load(self) -> MasConfig:
        """Load configuration from file."""
        if self.config_path.exists():
            try:
                import tomllib
                with open(self.config_path, "rb") as f:
                    data = tomllib.load(f)
                return MasConfig.model_validate(data)
            except Exception as e:
                click.echo(f"Warning: Failed to load config: {e}", err=True)
        
        return MasConfig()
    
    def save(self, config: Optional[MasConfig] = None) -> None:
        """Save configuration to file."""
        config = config or self.config
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            import tomli_w
            with open(self.config_path, "wb") as f:
                tomli_w.dump(config.model_dump(), f)
        except ImportError:
            click.echo("Warning: tomli-w not installed, cannot save config", err=True)
    
    def get_env_config(self) -> Dict[str, Any]:
        """Get configuration from environment variables."""
        env_config = {}
        
        if os.getenv("MAS_DEBUG"):
            env_config["debug"] = os.getenv("MAS_DEBUG").lower() in ("true", "1", "yes")
        
        if os.getenv("MAS_VERBOSE"):
            env_config["verbose"] = os.getenv("MAS_VERBOSE").lower() in ("true", "1", "yes")
        
        if os.getenv("MAS_CONFIG_DIR"):
            env_config["config_dir"] = Path(os.getenv("MAS_CONFIG_DIR"))
        
        if os.getenv("MAS_DATA_DIR"):
            env_config["data_dir"] = Path(os.getenv("MAS_DATA_DIR"))
        
        return env_config


_config_manager = ConfigManager()


def get_config() -> MasConfig:
    """Get global configuration instance."""
    return _config_manager.config


def set_config_path(path: Path) -> None:
    """Set global configuration path."""
    global _config_manager
    _config_manager = ConfigManager(path)