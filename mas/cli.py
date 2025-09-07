"""Main CLI entry point for MAS."""

import os
import sys
from pathlib import Path

import click

from mas import __version__, __title__, __description__
from mas.core.config import get_config, set_config_path
from mas.core.exceptions import handle_mas_error
from mas.utils.output import output
from mas.commands.config_cmd import config_group
from mas.commands.info_cmd import info_group


# Global options that apply to all commands
@click.group(
    context_settings={"help_option_names": ["-h", "--help"]},
    invoke_without_command=True
)
@click.option(
    "--config",
    "-c",
    type=click.Path(exists=True, path_type=Path),
    help="Path to configuration file"
)
@click.option(
    "--debug",
    is_flag=True,
    help="Enable debug mode"
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Enable verbose output"
)
@click.option(
    "--version",
    is_flag=True,
    help="Show version information"
)
@click.pass_context
@handle_mas_error
def main(
    ctx: click.Context,
    config: Path,
    debug: bool,
    verbose: bool,
    version: bool
) -> None:
    """MAS - A powerful CLI tool.
    
    MAS provides a comprehensive command-line interface for managing
    your projects and workflows.
    """
    # Set up global configuration
    if config:
        set_config_path(config)
    
    # Update config with CLI flags
    app_config = get_config()
    if debug:
        app_config.debug = True
    if verbose:
        app_config.verbose = True
    
    # Handle version flag
    if version:
        output.print_panel(
            f"[bold]{__title__}[/bold] v{__version__}\\n{__description__}",
            title="Version Information",
            border_style="blue"
        )
        return
    
    # Show welcome message if no command specified
    if ctx.invoked_subcommand is None:
        show_welcome()


def show_welcome() -> None:
    """Show welcome message and basic usage."""
    welcome_text = f"""[bold cyan]{__title__.upper()}[/bold cyan] - {__description__}

[bold]Quick Start:[/bold]
  [cyan]mas info version[/cyan]     Show version information
  [cyan]mas config show[/cyan]      Show current configuration
  [cyan]mas --help[/cyan]           Show all available commands

[bold]Command Groups:[/bold]
  [cyan]config[/cyan]               Manage configuration
  [cyan]info[/cyan]                 Show system information

Use [cyan]mas <command> --help[/cyan] for detailed help on any command."""
    
    output.print_panel(welcome_text, title="Welcome to MAS", border_style="blue")


# Register command groups
main.add_command(config_group)
main.add_command(info_group)


# Basic commands
@main.command()
@click.argument("name", required=False)
@click.option("--type", "-t", default="default", help="Type of item to create")
@handle_mas_error
def create(name: str, type: str) -> None:
    """Create a new item."""
    if not name:
        name = click.prompt("Enter name")
    
    output.success(f"Created {type}: {name}")


@main.command()
@click.option("--all", "-a", is_flag=True, help="Show all items")
@handle_mas_error
def list(all: bool) -> None:
    """List items."""
    if all:
        output.info("Showing all items")
    else:
        output.info("Showing default items")
    
    output.warning("No items found")


@main.command()
@click.argument("name")
@handle_mas_error
def delete(name: str) -> None:
    """Delete an item."""
    if click.confirm(f"Delete '{name}'?"):
        output.success(f"Deleted: {name}")
    else:
        output.info("Cancelled")


if __name__ == "__main__":
    main()