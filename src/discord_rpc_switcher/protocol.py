from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import json
import os
import struct
import uuid


OP_HANDSHAKE = 0
OP_FRAME = 1
OP_CLOSE = 2
OP_PING = 3
OP_PONG = 4


class RpcProtocolError(RuntimeError):
    """Raised when the Discord IPC protocol returns an invalid frame."""


@dataclass(frozen=True)
class Frame:
    opcode: int
    payload: dict[str, Any]


def encode_frame(opcode: int, payload: dict[str, Any]) -> bytes:
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return struct.pack("<II", opcode, len(body)) + body


def decode_frame(data: bytes) -> Frame:
    if len(data) < 8:
        raise RpcProtocolError("Frame is shorter than the 8-byte Discord IPC header.")
    opcode, length = struct.unpack("<II", data[:8])
    body = data[8:]
    if len(body) != length:
        raise RpcProtocolError(f"Frame length mismatch: expected {length}, got {len(body)}.")
    payload = json.loads(body.decode("utf-8"))
    if not isinstance(payload, dict):
        raise RpcProtocolError("Discord IPC payload must be a JSON object.")
    return Frame(opcode=opcode, payload=payload)


def read_frame(stream) -> Frame:
    header = stream.read(8)
    if len(header) != 8:
        raise RpcProtocolError("Could not read Discord IPC header.")
    opcode, length = struct.unpack("<II", header)
    body = stream.read(length)
    if len(body) != length:
        raise RpcProtocolError("Could not read complete Discord IPC payload.")
    return decode_frame(header + body)


def write_frame(stream, opcode: int, payload: dict[str, Any]) -> None:
    stream.write(encode_frame(opcode, payload))
    flush = getattr(stream, "flush", None)
    if callable(flush):
        flush()


def build_handshake(client_id: str) -> dict[str, Any]:
    return {"v": 1, "client_id": str(client_id)}


def build_set_activity(pid: int, activity: dict[str, Any]) -> dict[str, Any]:
    return {
        "cmd": "SET_ACTIVITY",
        "args": {"pid": pid, "activity": activity},
        "nonce": str(uuid.uuid4()),
    }


def build_clear_activity(pid: int) -> dict[str, Any]:
    return {
        "cmd": "SET_ACTIVITY",
        "args": {"pid": pid},
        "nonce": str(uuid.uuid4()),
    }
