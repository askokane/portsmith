import json
from rich.console import Console
from rich.table import Table
from portsmith.utils import check_platform, get_profiles_dir

console = Console()


def command() -> None:
    """List all saved profiles with their timestamp and port count."""
    check_platform()
    profiles_dir = get_profiles_dir()
    files = sorted(profiles_dir.glob("*.json"))

    if not files:
        console.print("[yellow]No saved profiles. Use 'portsmith save <name>' to create one.[/yellow]")
        return

    table = Table(
        title="Saved Profiles",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Name", style="bold")
    table.add_column("Saved At")
    table.add_column("Ports", justify="right")

    for f in files:
        try:
            data = json.loads(f.read_text())
            table.add_row(data["name"], data["saved_at"], str(len(data["ports"])))
        except (json.JSONDecodeError, KeyError):
            table.add_row(f.stem, "[red]corrupted[/red]", "[dim]-[/dim]")

    console.print(table)
