import json
import typer
from rich.console import Console
from rich.table import Table
from portsmith.utils import check_platform, get_listening_ports, get_user_pids

console = Console()


def command(
    json_output: bool = typer.Option(False, "--json", help="Output as JSON"),
    mine: bool = typer.Option(False, "--mine", help="Only show ports opened from this terminal session"),
) -> None:
    """Show all listening ports with PID, process name, port, protocol, and status."""
    check_platform()
    ports = get_listening_ports()

    if mine:
        user_pids = get_user_pids()
        ports = [p for p in ports if p.pid in user_pids]

    if json_output:
        data = [
            {
                "pid": p.pid,
                "name": p.name,
                "port": p.port,
                "protocol": p.protocol,
                "status": p.status,
            }
            for p in ports
        ]
        typer.echo(json.dumps(data, indent=2))
        return

    if not ports:
        console.print("[yellow]No listening ports found.[/yellow]")
        return

    table = Table(
        title="Active Listening Ports",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Port", justify="right", style="bold")
    table.add_column("Proto")
    table.add_column("PID", justify="right")
    table.add_column("Process")
    table.add_column("Status")
    table.add_column("Type")

    for p in ports:
        if p.is_system():
            type_label = "[yellow]system[/yellow]"
        else:
            type_label = "[green]user[/green]"

        table.add_row(
            str(p.port),
            p.protocol,
            str(p.pid) if p.pid else "[dim]-[/dim]",
            p.name,
            p.status,
            type_label,
        )

    console.print(table)
