import time
import typer
from rich.console import Console
from rich.table import Table
from rich.live import Live
from portsmith.utils import check_platform, get_listening_ports, get_user_pids, PortInfo

console = Console()


def _build_table(
    ports: list[PortInfo],
    new_ports: set[int],
    closed_ports: set[int],
) -> Table:
    table = Table(
        title="Active Ports  [dim](Ctrl+C to exit)[/dim]",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Port", justify="right", style="bold")
    table.add_column("Proto")
    table.add_column("PID", justify="right")
    table.add_column("Process")
    table.add_column("Status")
    table.add_column("Change", justify="center")

    for p in ports:
        if p.port in new_ports:
            change = "[bold green]NEW[/bold green]"
            port_str = f"[green]{p.port}[/green]"
        else:
            change = ""
            port_str = str(p.port)

        table.add_row(
            port_str,
            p.protocol,
            str(p.pid) if p.pid else "[dim]-[/dim]",
            p.name,
            p.status,
            change,
        )

    for port in sorted(closed_ports):
        table.add_row(
            f"[red]{port}[/red]",
            "", "", "", "",
            "[bold red]CLOSED[/bold red]",
        )

    return table


def command(
    mine: bool = typer.Option(False, "--mine", help="Only show ports opened from this terminal session"),
) -> None:
    """Live-updating view of all active ports. Refreshes every 2 seconds."""
    check_platform()

    def _filtered_ports():
        ports = get_listening_ports()
        if mine:
            user_pids = get_user_pids()
            ports = [p for p in ports if p.pid in user_pids]
        return ports

    prev_ports: set[int] = {p.port for p in _filtered_ports()}

    try:
        with Live(console=console, refresh_per_second=2) as live:
            while True:
                ports = _filtered_ports()
                current = {p.port for p in ports}
                new_ports = current - prev_ports
                closed_ports = prev_ports - current
                live.update(_build_table(ports, new_ports, closed_ports))
                prev_ports = current
                time.sleep(2)
    except KeyboardInterrupt:
        console.print("\n[yellow]Stopped watching.[/yellow]")
