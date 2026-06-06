import typer
import psutil
from rich.console import Console
from portsmith.utils import check_platform, get_listening_ports

console = Console()


def command(
    port: int = typer.Argument(..., help="Port number of the process to kill"),
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation prompt"),
) -> None:
    """Kill the process listening on the given port."""
    check_platform()
    ports = get_listening_ports()
    matches = [p for p in ports if p.port == port]

    if not matches:
        console.print(f"[red]No process found listening on port {port}.[/red]")
        raise typer.Exit(1)

    target = matches[0]

    if not target.pid:
        console.print(
            f"[red]Cannot kill process on port {port}: PID unknown. "
            "Try running with sudo.[/red]"
        )
        raise typer.Exit(1)

    if not force:
        confirmed = typer.confirm(
            f"Kill {target.name} (PID {target.pid}) on port {port}?"
        )
        if not confirmed:
            console.print("[yellow]Aborted.[/yellow]")
            raise typer.Exit()

    try:
        proc = psutil.Process(target.pid)
        proc.terminate()
        console.print(
            f"[green]Killed[/green] [bold]{target.name}[/bold] "
            f"(PID {target.pid}) on port [bold]{port}[/bold]."
        )
    except psutil.NoSuchProcess:
        console.print(f"[yellow]Process {target.pid} was already gone.[/yellow]")
    except psutil.AccessDenied:
        console.print(
            f"[red]Permission denied killing PID {target.pid}. "
            "Try running with sudo.[/red]"
        )
        raise typer.Exit(1)
