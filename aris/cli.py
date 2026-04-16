"""CLI for Aris."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console

from aris.config import Config, get_config
from aris.session import Session, SessionManager
from aris.tui import run_tui


app = typer.Typer(
    name="aris",
    help="Aris - Agent CLI with interactive TUI",
    add_completion=False,
)
console = Console()


@app.command()
def chat(
    session: Optional[str] = typer.Option(None, "--session", "-s", help="Session ID to resume"),
    new: bool = typer.Option(False, "--new", "-n", help="Create a new session"),
) -> None:
    """Start an interactive chat session."""
    config = get_config()
    session_manager = SessionManager(config.session_dir)

    if new or session is None:
        current_session = session_manager.create_session()
        console.print(f"[green]Created new session:[/green] {current_session.id}")
    elif session:
        current_session = session_manager.get_session(session)
        if current_session is None:
            console.print(f"[red]Session not found:[/red] {session}", file=sys.stderr)
            raise typer.Exit(1)
    
    run_tui(current_session)


@app.command()
def index(
    action: str = typer.Argument(..., help="Action: add, remove, search"),
    path: Optional[str] = typer.Option(None, "--path", "-p", help="File or directory path"),
    query: Optional[str] = typer.Option(None, "--query", "-q", help="Search query"),
) -> None:
    """Manage knowledge index."""
    console.print(f"[blue]Index action:[/blue] {action}")
    
    if action == "add":
        if not path:
            console.print("[red]Error:[/red] --path required for add", file=sys.stderr)
            raise typer.Exit(1)
        console.print(f"Adding [cyan]{path}[/cyan] to index")
    
    elif action == "remove":
        if not path:
            console.print("[red]Error:[/red] --path required for remove", file=sys.stderr)
            raise typer.Exit(1)
        console.print(f"Removing [cyan]{path}[/cyan] from index")
    
    elif action == "search":
        if not query:
            console.print("[red]Error:[/red] --query required for search", file=sys.stderr)
            raise typer.Exit(1)
        console.print(f"Searching for [cyan]{query}[/cyan]")
    
    else:
        console.print(f"[red]Unknown action:[/red] {action}", file=sys.stderr)
        raise typer.Exit(1)


@app.command()
def run(
    task: str = typer.Argument(..., help="Task to execute"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output"),
) -> None:
    """Execute a task non-interactively."""
    console.print(f"[blue]Running task:[/blue] {task}")
    
    if verbose:
        console.print("[dim]Verbose mode enabled[/dim]")
    
    console.print("[green]Task completed[/green]")


@app.command()
def status() -> None:
    """Show system status and configuration."""
    config = get_config()
    session_manager = SessionManager(config.session_dir)
    sessions = session_manager.list_sessions()

    console.print("[bold]Aris Status[/bold]")
    console.print("")
    console.print("[bold]Configuration:[/bold]")
    console.print(f"  Model:          {config.model}")
    console.print(f"  Max iterations: {config.max_iterations}")
    console.print(f"  Workspace:      {config.workspace_path}")
    console.print(f"  Session dir:    {config.session_dir}")
    console.print("")
    console.print(f"[bold]Sessions ({len(sessions)}):[/bold]")
    
    if sessions:
        for s in sessions[:10]:
            console.print(f"  - {s.id}: {s.name} ({len(s.messages)} messages)")
    else:
        console.print("  No sessions")


@app.command()
def session(
    action: str = typer.Argument(..., help="Action: list, delete, info"),
    session_id: Optional[str] = typer.Option(None, "--id", help="Session ID"),
) -> None:
    """Manage sessions."""
    config = get_config()
    session_manager = SessionManager(config.session_dir)

    if action == "list":
        sessions = session_manager.list_sessions()
        console.print(f"[bold]Sessions ({len(sessions)}):[/bold]")
        for s in sessions:
            console.print(f"  - {s.id}: {s.name}")

    elif action == "delete":
        if not session_id:
            console.print("[red]Error:[/red] --id required for delete", file=sys.stderr)
            raise typer.Exit(1)
        
        if session_manager.delete_session(session_id):
            console.print(f"[green]Deleted session:[/green] {session_id}")
        else:
            console.print(f"[red]Session not found:[/red] {session_id}", file=sys.stderr)

    elif action == "info":
        if not session_id:
            console.print("[red]Error:[/red] --id required for info", file=sys.stderr)
            raise typer.Exit(1)
        
        session = session_manager.get_session(session_id)
        if session:
            console.print(f"[bold]Session:[/bold] {session.name}")
            console.print(f"  ID:        {session.id}")
            console.print(f"  Created:   {session.created_at}")
            console.print(f"  Messages:  {len(session.messages)}")
        else:
            console.print(f"[red]Session not found:[/red] {session_id}", file=sys.stderr)

    else:
        console.print(f"[red]Unknown action:[/red] {action}", file=sys.stderr)
        raise typer.Exit(1)


def main() -> None:
    """Main entry point."""
    app()


if __name__ == "__main__":
    main()