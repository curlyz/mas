"""Output utilities for MAS CLI."""

import sys
from typing import Any, Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

from mas.core.config import get_config


class OutputManager:
    """Manages CLI output with different verbosity levels."""
    
    def __init__(self) -> None:
        """Initialize output manager."""
        self.console = Console()
        self.config = get_config()
    
    def info(self, message: str, **kwargs: Any) -> None:
        """Print info message."""
        if self.config.verbose:
            self.console.print(f"[blue]ℹ[/blue] {message}", **kwargs)
    
    def success(self, message: str, **kwargs: Any) -> None:
        """Print success message."""
        self.console.print(f"[green]✓[/green] {message}", **kwargs)
    
    def warning(self, message: str, **kwargs: Any) -> None:
        """Print warning message."""
        self.console.print(f"[yellow]⚠[/yellow] {message}", **kwargs)
    
    def error(self, message: str, **kwargs: Any) -> None:
        """Print error message."""
        self.console.print(f"[red]✗[/red] {message}", err=True, **kwargs)
    
    def debug(self, message: str, **kwargs: Any) -> None:
        """Print debug message."""
        if self.config.debug:
            self.console.print(f"[dim]DEBUG: {message}[/dim]", **kwargs)
    
    def print_panel(
        self, 
        content: str, 
        title: Optional[str] = None, 
        border_style: str = "blue"
    ) -> None:
        """Print content in a panel."""
        self.console.print(Panel(content, title=title, border_style=border_style))
    
    def print_table(self, table: Table) -> None:
        """Print a table."""
        self.console.print(table)
    
    def print_code(self, code: str, language: str = "python") -> None:
        """Print syntax-highlighted code."""
        syntax = Syntax(code, language, theme="monokai", line_numbers=True)
        self.console.print(syntax)
    
    def progress(self, *args, **kwargs) -> Progress:
        """Create a progress bar."""
        return Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console,
            *args,
            **kwargs
        )


# Global output manager instance
output = OutputManager()


def echo_success(message: str) -> None:
    """Print success message using click."""
    click.echo(click.style(f"✓ {message}", fg="green"))


def echo_error(message: str) -> None:
    """Print error message using click."""
    click.echo(click.style(f"✗ {message}", fg="red"), err=True)


def echo_warning(message: str) -> None:
    """Print warning message using click."""
    click.echo(click.style(f"⚠ {message}", fg="yellow"))


def echo_info(message: str) -> None:
    """Print info message using click."""
    click.echo(click.style(f"ℹ {message}", fg="blue"))


def confirm_action(message: str, default: bool = False) -> bool:
    """Ask for user confirmation."""
    return click.confirm(message, default=default)