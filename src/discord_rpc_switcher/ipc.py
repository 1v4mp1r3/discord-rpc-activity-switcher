from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import socket
import sys


MAX_PIPE_INDEX = 10


@dataclass(frozen=True)
class IpcEndpoint:
    path: str
    kind: str
    exists: bool


def ipc_candidates() -> list[IpcEndpoint]:
    if sys.platform == "win32":
        candidates = [fr"\\?\pipe\discord-ipc-{index}" for index in range(MAX_PIPE_INDEX)]
        return [IpcEndpoint(path=path, kind="windows-named-pipe", exists=Path(path).exists()) for path in candidates]

    bases = [
        os.environ.get("XDG_RUNTIME_DIR"),
        os.environ.get("TMPDIR"),
        "/tmp",
        "/var/tmp",
        f"/run/user/{os.getuid()}" if hasattr(os, "getuid") else None,
    ]
    seen: set[str] = set()
    endpoints: list[IpcEndpoint] = []
    for base in bases:
        if not base:
            continue
        for index in range(MAX_PIPE_INDEX):
            path = str(Path(base) / f"discord-ipc-{index}")
            if path in seen:
                continue
            seen.add(path)
            endpoints.append(IpcEndpoint(path=path, kind="unix-socket", exists=Path(path).exists()))
    return endpoints


def first_existing_endpoint() -> IpcEndpoint | None:
    return next((endpoint for endpoint in ipc_candidates() if endpoint.exists), None)


def open_ipc(endpoint: IpcEndpoint | None = None):
    endpoint = endpoint or first_existing_endpoint()
    if endpoint is None:
        raise FileNotFoundError("Discord IPC endpoint was not found. Is the desktop client running?")

    if endpoint.kind == "windows-named-pipe":
        return open(endpoint.path, "r+b", buffering=0)

    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.connect(endpoint.path)
    return sock.makefile("rwb", buffering=0)
