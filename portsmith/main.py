import typer
from portsmith.commands import list_ports, kill, watch, save, restore, profiles

app = typer.Typer(
    name="portsmith",
    help="portsmith — local port management CLI",
    no_args_is_help=True,
)

app.command("list")(list_ports.command)
app.command("kill")(kill.command)
app.command("watch")(watch.command)
app.command("save")(save.command)
app.command("restore")(restore.command)
app.command("profiles")(profiles.command)

if __name__ == "__main__":
    app()
