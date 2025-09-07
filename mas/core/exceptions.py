"""Custom exceptions for MAS CLI."""

import click


class MasError(Exception):
    """Base exception for MAS CLI."""
    
    def __init__(self, message: str, exit_code: int = 1) -> None:
        """Initialize exception."""
        super().__init__(message)
        self.message = message
        self.exit_code = exit_code


class MasConfigError(MasError):
    """Configuration related error."""
    
    def __init__(self, message: str) -> None:
        """Initialize configuration error."""
        super().__init__(f"Configuration error: {message}")


class MasCommandError(MasError):
    """Command execution error."""
    
    def __init__(self, message: str, exit_code: int = 1) -> None:
        """Initialize command error."""
        super().__init__(f"Command error: {message}", exit_code)


class MasValidationError(MasError):
    """Validation error."""
    
    def __init__(self, message: str) -> None:
        """Initialize validation error."""
        super().__init__(f"Validation error: {message}")


def handle_mas_error(func):
    """Decorator to handle MAS errors gracefully."""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except MasError as e:
            click.echo(click.style(f"Error: {e.message}", fg="red"), err=True)
            raise click.Abort() from e
        except KeyboardInterrupt:
            click.echo(click.style("\nAborted!", fg="yellow"), err=True)
            raise click.Abort()
        except Exception as e:
            click.echo(click.style(f"Unexpected error: {e}", fg="red"), err=True)
            raise click.Abort() from e
    
    return wrapper