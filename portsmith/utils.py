import os
import sys
import socket
import psutil
from dataclasses import dataclass


def check_platform() -> None:
    pass


@dataclass
class PortInfo:
    pid: int
    name: str
    port: int
    protocol: str
    status: str

    def is_system(self) -> bool:
        return self.port < 1024


def _get_process_name(pid: int) -> str:
    if not pid:
        return "unknown"
    try:
        return psutil.Process(pid).name()
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return "unknown"


def get_listening_ports() -> list[PortInfo]:
    seen: dict[tuple[int, str], PortInfo] = {}
    try:
        for conn in psutil.net_connections(kind="inet"):
            if not conn.laddr:
                continue
            if conn.type == socket.SOCK_STREAM and conn.status != "LISTEN":
                continue

            port = conn.laddr.port
            protocol = "TCP" if conn.type == socket.SOCK_STREAM else "UDP"
            key = (port, protocol)
            if key in seen:
                continue

            status = conn.status if conn.type == socket.SOCK_STREAM else "N/A"
            pid = conn.pid or 0
            seen[key] = PortInfo(
                pid=pid,
                name=_get_process_name(pid),
                port=port,
                protocol=protocol,
                status=status,
            )
    except psutil.AccessDenied:
        pass
    return sorted(seen.values(), key=lambda x: x.port)


def get_current_username() -> str | None:
    try:
        return psutil.Process(os.getpid()).username()
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return None


def get_user_pids() -> set[int]:
    """Return PIDs of all processes running as the current user."""
    username = get_current_username()
    if not username:
        return set()
    pids: set[int] = set()
    for proc in psutil.process_iter(["pid", "username"]):
        try:
            if proc.info["username"] == username:
                pids.add(proc.info["pid"])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return pids


def get_profiles_dir():
    from pathlib import Path
    d = Path.home() / ".portsmith" / "profiles"
    d.mkdir(parents=True, exist_ok=True)
    return d
