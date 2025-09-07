"""Helper utilities for MAS CLI."""

import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import click

from mas.core.exceptions import MasCommandError


def run_command(
    cmd: Union[str, List[str]],
    cwd: Optional[Path] = None,
    capture_output: bool = True,
    check: bool = True,
    **kwargs: Any
) -> subprocess.CompletedProcess:
    """Run a shell command with proper error handling."""
    if isinstance(cmd, str):
        cmd = cmd.split()
    
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=capture_output,
            text=True,
            check=check,
            **kwargs
        )
        return result
    except subprocess.CalledProcessError as e:
        raise MasCommandError(
            f"Command failed: {' '.join(cmd)}\n"
            f"Exit code: {e.returncode}\n"
            f"Error: {e.stderr}"
        )
    except FileNotFoundError as e:
        raise MasCommandError(f"Command not found: {cmd[0]}")


def find_project_root(start_path: Optional[Path] = None) -> Optional[Path]:
    """Find project root by looking for common project files."""
    current = start_path or Path.cwd()
    
    project_markers = {
        "pyproject.toml",
        "setup.py",
        "requirements.txt",
        "Pipfile",
        "poetry.lock",
        ".git",
    }
    
    while current != current.parent:
        if any((current / marker).exists() for marker in project_markers):
            return current
        current = current.parent
    
    return None


def ensure_dir(path: Path) -> Path:
    """Ensure directory exists, create if it doesn't."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def safe_delete(path: Path, confirm: bool = True) -> bool:
    """Safely delete a file or directory with confirmation."""
    if not path.exists():
        return False
    
    if confirm and not click.confirm(f"Delete {path}?"):
        return False
    
    try:
        if path.is_dir():
            import shutil
            shutil.rmtree(path)
        else:
            path.unlink()
        return True
    except Exception as e:
        raise MasCommandError(f"Failed to delete {path}: {e}")


def get_editor() -> str:
    """Get preferred editor from environment."""
    return os.environ.get("EDITOR", "nano")


def open_in_editor(file_path: Path) -> None:
    """Open file in user's preferred editor."""
    editor = get_editor()
    try:
        subprocess.run([editor, str(file_path)], check=True)
    except subprocess.CalledProcessError:
        raise MasCommandError(f"Failed to open {file_path} with {editor}")
    except FileNotFoundError:
        raise MasCommandError(f"Editor not found: {editor}")


def validate_name(name: str) -> str:
    """Validate and sanitize a name."""
    if not name or not name.strip():
        raise click.BadParameter("Name cannot be empty")
    
    name = name.strip().lower()
    
    # Basic validation
    if not name.replace("-", "").replace("_", "").isalnum():
        raise click.BadParameter("Name must contain only alphanumeric characters, hyphens, and underscores")
    
    if name.startswith("-") or name.endswith("-"):
        raise click.BadParameter("Name cannot start or end with a hyphen")
    
    return name


def format_size(size_bytes: int) -> str:
    """Format file size in human readable format."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f}{unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f}PB"


def truncate_string(text: str, max_length: int = 50) -> str:
    """Truncate string with ellipsis if too long."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."