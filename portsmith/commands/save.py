import json
from datetime import datetime
import typer
from rich.console import Console
from portsmith.utils import check_platform, get_listening_ports, get_profiles_dir

console = Console()


def command(
    name: str = typer.Argument(..., help="Name for the profile snapshot"),
) -> None:
    """Save a snapshot of currently active user ports (>=1024) to ~/.portsmith/profiles/<name>.json."""
    check_platform()
    ports = get_listening_ports()
    user_ports = [p for p in ports if not p.is_system()]

    profile = {
        "name": name,
        "saved_at": datetime.now().isoformat(),
        "ports": [
            {
                "pid": p.pid,
                "name": p.name,
                "port": p.port,
                "protocol": p.protocol,
                "status": p.status,
            }
            for p in user_ports
        ],
    }

    path = get_profiles_dir() / f"{name}.json"
    path.write_text(json.dumps(profile, indent=2))
    console.print(
        f"[green]Saved[/green] [bold]{len(user_ports)}[/bold] user port(s) "
        f"to profile [bold]'{name}'[/bold] ({path})"
    )
