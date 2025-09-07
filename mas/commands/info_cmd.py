"""Info and system commands for MAS CLI."""

import platform
import sys
from pathlib import Path

import click
from rich.table import Table

from mas import __version__, __title__, __description__
from mas.core.exceptions import handle_mas_error
from mas.utils.output import output
from mas.utils.helpers import find_project_root, format_size


@click.group("info")
def info_group() -> None:
    """Show system and project information."""
    pass


@info_group.command("version")
@handle_mas_error
def version() -> None:
    """Show version information."""
    table = Table(title="MAS CLI Version Information")
    table.add_column("Component", style="cyan")
    table.add_column("Version", style="white")
    
    table.add_row("MAS CLI", __version__)
    table.add_row("Python", f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    table.add_row("Platform", platform.platform())
    table.add_row("Architecture", platform.machine())
    
    output.print_table(table)


@info_group.command("system")
@handle_mas_error
def system() -> None:
    """Show detailed system information."""
    table = Table(title="System Information")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="white")
    
    table.add_row("Operating System", platform.system())
    table.add_row("OS Release", platform.release())
    table.add_row("OS Version", platform.version())
    table.add_row("Machine Type", platform.machine())
    table.add_row("Processor", platform.processor())
    table.add_row("Python Version", sys.version)
    table.add_row("Python Executable", sys.executable)
    
    output.print_table(table)


@info_group.command("project")
@handle_mas_error
def project() -> None:
    """Show current project information."""
    project_root = find_project_root()
    
    if not project_root:
        output.warning("No project found in current directory or parents")
        return
    
    table = Table(title="Project Information")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="white")
    
    table.add_row("Project Root", str(project_root))
    table.add_row("Current Directory", str(Path.cwd()))
    
    # Check for common project files
    project_files = [
        "pyproject.toml",
        "setup.py",
        "requirements.txt",
        "Pipfile",
        "poetry.lock",
        "package.json",
        "Cargo.toml",
        "go.mod",
    ]
    
    found_files = []
    for file in project_files:
        file_path = project_root / file
        if file_path.exists():
            size = format_size(file_path.stat().st_size)
            found_files.append(f"{file} ({size})")
    
    if found_files:
        table.add_row("Project Files", "\\n".join(found_files))
    
    # Check for VCS
    if (project_root / ".git").exists():
        table.add_row("Version Control", "Git")
    elif (project_root / ".hg").exists():
        table.add_row("Version Control", "Mercurial")
    elif (project_root / ".svn").exists():
        table.add_row("Version Control", "Subversion")
    
    output.print_table(table)


@info_group.command("env")
@handle_mas_error
def environment() -> None:
    """Show environment variables relevant to MAS."""
    import os
    
    table = Table(title="Environment Variables")
    table.add_column("Variable", style="cyan")
    table.add_column("Value", style="white")
    
    mas_vars = [key for key in os.environ.keys() if key.startswith("MAS_")]
    
    if not mas_vars:
        output.info("No MAS-specific environment variables found")
        return
    
    for var in sorted(mas_vars):
        table.add_row(var, os.environ[var])
    
    output.print_table(table)