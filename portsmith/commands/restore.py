import json
import typer
from rich.console import Console
from rich.table import Table
from portsmith.utils import check_platform, get_listening_ports, get_profiles_dir

console = Console()


def command(
    name: str = typer.Argument(..., help="Name of the profile to check"),
) -> None:
    """Show which saved ports are still running and which are missing."""
    check_platform()
    path = get_profiles_dir() / f"{name}.json"

    if not path.exists():
        console.print(f"[red]Profile '{name}' not found.[/red]")
        raise typer.Exit(1)

    profile = json.loads(path.read_text())
    saved_ports: dict[int, dict] = {p["port"]: p for p in profile["ports"]}
    active_ports: set[int] = {p.port for p in get_listening_ports()}

    table = Table(
        title=f"Profile: {name}  [dim](saved {profile['saved_at']})[/dim]",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Port", justify="right")
    table.add_column("Process")
    table.add_column("Status")

    missing: list[dict] = []
    for port, info in sorted(saved_ports.items()):
        if port in active_ports:
            table.add_row(str(port), info["name"], "[green]running[/green]")
        else:
            table.add_row(str(port), info["name"], "[red]missing[/red]")
            missing.append(info)

    console.print(table)

    if missing:
        console.print(
            "\n[bold yellow]The following processes are no longer running:[/bold yellow]"
        )
        for info in missing:
            console.print(
                f"  [dim]# Restart '{info['name']}' and have it listen on port {info['port']}[/dim]"
            )
