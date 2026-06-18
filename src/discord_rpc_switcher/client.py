from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import os

from .activity import Activity
from .ipc import IpcEndpoint, open_ipc
from .protocol import (
    OP_FRAME,
    OP_HANDSHAKE,
    build_clear_activity,
    build_handshake,
    build_set_activity,
    read_frame,
    write_frame,
)


@dataclass
class DiscordRpcClient:
    client_id: str
    endpoint: IpcEndpoint | None = None

    def _request(self, payload: dict[str, Any]) -> dict[str, Any]:
        with open_ipc(self.endpoint) as stream:
            write_frame(stream, OP_HANDSHAKE, build_handshake(self.client_id))
            read_frame(stream)
            write_frame(stream, OP_FRAME, payload)
            return read_frame(stream).payload

    def set_activity(self, activity: Activity, pid: int | None = None) -> dict[str, Any]:
        return self._request(build_set_activity(pid or os.getpid(), activity.to_payload()))

    def clear_activity(self, pid: int | None = None) -> dict[str, Any]:
        return self._request(build_clear_activity(pid or os.getpid()))
