"""Main CLI entry point for agents."""

import click
from rich.console import Console
from rich.panel import Panel

console = Console()


@click.group(invoke_without_command=True)
@click.option("--version", is_flag=True, help="Show version information")
@click.pass_context
def cli(ctx: click.Context, version: bool) -> None:
    """Agents CLI - A tool for managing AI agents."""
    if version:
        from agents import __version__
        console.print(f"Agents CLI v{__version__}")
        return
    
    if ctx.invoked_subcommand is None:
        console.print(
            Panel(
                "[bold blue]Agents CLI[/bold blue]\n\n"
                "A command-line tool for managing AI agents.\n\n"
                "Use [cyan]agents --help[/cyan] to see available commands.",
                title="Welcome",
                border_style="blue"
            )
        )


@cli.command()
@click.option("--name", "-n", help="Agent name")
@click.option("--type", "-t", default="general", help="Agent type")
def create(name: str, type: str) -> None:
    """Create a new agent."""
    if not name:
        name = click.prompt("Enter agent name")
    
    console.print(f"[green]✓[/green] Creating agent: {name} (type: {type})")
    console.print("[dim]Agent created successfully![/dim]")


@cli.command()
def list() -> None:
    """List all available agents."""
    console.print("[blue]📋 Available agents:[/blue]")
    console.print("[dim]No agents found. Use 'agents create' to create one.[/dim]")


@cli.command()
@click.argument("name")
def run(name: str) -> None:
    """Run an agent."""
    console.print(f"[yellow]🚀 Running agent: {name}[/yellow]")
    console.print("[dim]Agent execution completed.[/dim]")


@cli.command()
@click.argument("name")
def delete(name: str) -> None:
    """Delete an agent."""
    if click.confirm(f"Are you sure you want to delete agent '{name}'?"):
        console.print(f"[red]🗑️  Deleted agent: {name}[/red]")
    else:
        console.print("[dim]Operation cancelled.[/dim]")


if __name__ == "__main__":
    cli()