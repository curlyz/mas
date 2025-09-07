"""Configuration commands for MAS CLI."""

from pathlib import Path
from typing import Optional

import click
from rich.table import Table

from mas.core.config import get_config, set_config_path, ConfigManager
from mas.core.exceptions import handle_mas_error
from mas.utils.output import output


@click.group("config")
def config_group() -> None:
    """Manage MAS configuration."""
    pass


@config_group.command("show")
@handle_mas_error
def show_config() -> None:
    """Show current configuration."""
    config = get_config()
    
    table = Table(title="MAS Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="white")
    
    table.add_row("Debug", str(config.debug))
    table.add_row("Verbose", str(config.verbose))
    table.add_row("Config Dir", str(config.config_dir))
    table.add_row("Data Dir", str(config.data_dir))
    
    output.print_table(table)


@config_group.command("set")
@click.argument("key")
@click.argument("value")
@handle_mas_error
def set_config(key: str, value: str) -> None:
    """Set a configuration value."""
    config = get_config()
    config_manager = ConfigManager()
    
    # Convert string values to appropriate types
    if value.lower() in ("true", "false"):
        typed_value = value.lower() == "true"
    elif value.isdigit():
        typed_value = int(value)
    else:
        typed_value = value
    
    if hasattr(config, key):
        setattr(config, key, typed_value)
        config_manager.save(config)
        output.success(f"Set {key} = {typed_value}")
    else:
        output.error(f"Unknown configuration key: {key}")


@config_group.command("reset")
@click.option("--confirm", is_flag=True, help="Skip confirmation prompt")
@handle_mas_error
def reset_config(confirm: bool) -> None:
    """Reset configuration to defaults."""
    if not confirm and not click.confirm("Reset all configuration to defaults?"):
        output.info("Configuration reset cancelled")
        return
    
    config_manager = ConfigManager()
    config_path = config_manager.config_path
    
    if config_path.exists():
        config_path.unlink()
        output.success("Configuration reset to defaults")
    else:
        output.info("Configuration already at defaults")


@config_group.command("path")
@handle_mas_error
def show_config_path() -> None:
    """Show configuration file path."""
    config_manager = ConfigManager()
    output.info(f"Configuration file: {config_manager.config_path}")
    
    if config_manager.config_path.exists():
        output.success("Configuration file exists")
    else:
        output.warning("Configuration file does not exist (using defaults)")


@config_group.command("edit")
@handle_mas_error
def edit_config() -> None:
    """Edit configuration file."""
    from sat.utils.helpers import open_in_editor
    
    config_manager = ConfigManager()
    
    # Ensure config file exists
    if not config_manager.config_path.exists():
        config_manager.save()
        output.info("Created default configuration file")
    
    open_in_editor(config_manager.config_path)