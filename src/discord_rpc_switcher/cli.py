from __future__ import annotations

from argparse import ArgumentParser, Namespace
from typing import Any
import json
import os
import sys

from .activity import ACTIVITY_TYPES, Activity, ActivityError, Button, timestamp_now
from .client import DiscordRpcClient
from .config import load_profile
from .ipc import ipc_candidates


def _print_json(data: dict[str, Any]) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True))


def _activity_from_args(args: Namespace) -> Activity:
    buttons: list[Button] = []
    if args.button_label or args.button_url:
        buttons.append(Button(label=args.button_label or "", url=args.button_url or ""))
    if args.button2_label or args.button2_url:
        buttons.append(Button(label=args.button2_label or "", url=args.button2_url or ""))

    start_timestamp = timestamp_now() if args.start_now else args.start_timestamp
    return Activity(
        details=args.details,
        state=args.state,
        activity_type=args.activity_type,
        start_timestamp=start_timestamp,
        end_timestamp=args.end_timestamp,
        large_image=args.large_image,
        large_text=args.large_text,
        small_image=args.small_image,
        small_text=args.small_text,
        party_id=args.party_id,
        party_size=args.party_size,
        party_max=args.party_max,
        buttons=tuple(buttons),
    )


def _send(args: Namespace) -> int:
    activity = _activity_from_args(args)
    payload = activity.to_payload()
    if args.dry_run:
        _print_json({"client_id": args.client_id, "pid": args.pid or os.getpid(), "activity": payload})
        return 0
    response = DiscordRpcClient(args.client_id).set_activity(activity, pid=args.pid)
    _print_json(response)
    return 0


def _switch(args: Namespace) -> int:
    profile = load_profile(args.config, args.profile)
    payload = profile.activity.to_payload()
    if args.dry_run:
        _print_json({"client_id": profile.client_id, "profile": args.profile, "activity": payload})
        return 0
    response = DiscordRpcClient(profile.client_id).set_activity(profile.activity, pid=args.pid)
    _print_json(response)
    return 0


def _clear(args: Namespace) -> int:
    if args.dry_run:
        _print_json({"client_id": args.client_id, "pid": args.pid or os.getpid(), "activity": None})
        return 0
    response = DiscordRpcClient(args.client_id).clear_activity(pid=args.pid)
    _print_json(response)
    return 0


def _doctor(_: Namespace) -> int:
    endpoints = ipc_candidates()
    _print_json({"endpoints": [endpoint.__dict__ for endpoint in endpoints], "found": any(e.exists for e in endpoints)})
    return 0


def _add_common_activity_args(parser: ArgumentParser) -> None:
    parser.add_argument("--client-id", required=True, help="Discord application client ID.")
    parser.add_argument("--details", help="Top line of Rich Presence text.")
    parser.add_argument("--state", help="Second line of Rich Presence text.")
    parser.add_argument("--type", dest="activity_type", choices=sorted(ACTIVITY_TYPES), default="playing")
    parser.add_argument("--start-now", action="store_true", help="Set start timestamp to current time.")
    parser.add_argument("--start-timestamp", type=int, help="Unix timestamp for activity start.")
    parser.add_argument("--end-timestamp", type=int, help="Unix timestamp for activity end.")
    parser.add_argument("--large-image", help="Discord Developer Portal asset key.")
    parser.add_argument("--large-text", help="Tooltip for large image.")
    parser.add_argument("--small-image", help="Discord Developer Portal asset key.")
    parser.add_argument("--small-text", help="Tooltip for small image.")
    parser.add_argument("--party-id", help="Stable party/session ID.")
    parser.add_argument("--party-size", type=int, help="Current party size.")
    parser.add_argument("--party-max", type=int, help="Maximum party size.")
    parser.add_argument("--button-label", help="Primary button label.")
    parser.add_argument("--button-url", help="Primary button URL.")
    parser.add_argument("--button2-label", help="Secondary button label.")
    parser.add_argument("--button2-url", help="Secondary button URL.")
    parser.add_argument("--pid", type=int, help="Process ID to report to Discord. Defaults to this process.")
    parser.add_argument("--dry-run", action="store_true", help="Print payload without connecting to Discord.")


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(prog="discord-rpc-switcher", description="Switch Discord Rich Presence profiles through local RPC IPC.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    send = subparsers.add_parser("send", help="Send one activity built from CLI flags.")
    _add_common_activity_args(send)
    send.set_defaults(func=_send)

    switch = subparsers.add_parser("switch", help="Send a named activity profile from a JSON config.")
    switch.add_argument("profile", help="Profile name from config.")
    switch.add_argument("--config", default="rpc-profiles.json", help="Path to profile config JSON.")
    switch.add_argument("--pid", type=int, help="Process ID to report to Discord. Defaults to this process.")
    switch.add_argument("--dry-run", action="store_true", help="Print payload without connecting to Discord.")
    switch.set_defaults(func=_switch)

    clear = subparsers.add_parser("clear", help="Clear current activity for the configured app.")
    clear.add_argument("--client-id", required=True, help="Discord application client ID.")
    clear.add_argument("--pid", type=int, help="Process ID to report to Discord. Defaults to this process.")
    clear.add_argument("--dry-run", action="store_true", help="Print payload without connecting to Discord.")
    clear.set_defaults(func=_clear)

    doctor = subparsers.add_parser("doctor", help="List local Discord IPC endpoints.")
    doctor.set_defaults(func=_doctor)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (ActivityError, OSError, RuntimeError) as exc:
        print(f"discord-rpc-switcher: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
