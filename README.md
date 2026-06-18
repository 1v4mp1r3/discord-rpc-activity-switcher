# Discord RPC Activity Switcher

[![CI](https://github.com/1v4mp1r3/discord-rpc-activity-switcher/actions/workflows/ci.yml/badge.svg)](https://github.com/1v4mp1r3/discord-rpc-activity-switcher/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A tiny Python CLI for switching Discord Rich Presence profiles through Discord Desktop's local RPC IPC bridge.

It is built for personal developer statuses, stream layouts, small game projects, and scripts that need clean Rich Presence updates without a bot token, user token, or heavyweight SDK wrapper.

## Features

- `send`: build and send one Rich Presence activity from CLI flags.
- `switch`: load a named profile from JSON and send it.
- `clear`: clear the current activity for your Discord application.
- `doctor`: list local Discord IPC endpoints.
- `--dry-run`: print the exact payload without connecting to Discord.
- Cross-platform endpoint discovery for Windows named pipes and Unix sockets.

## Install

```bash
python -m pip install -e .
```

## Quick Start

Create a Discord application, copy its client ID, and keep Discord Desktop running.

Dry-run a payload:

```bash
discord-rpc-switcher send \
  --client-id 123456789012345678 \
  --details "Building a side project" \
  --state "Python CLI" \
  --large-image terminal \
  --large-text Terminal \
  --button-label GitHub \
  --button-url https://github.com/1v4mp1r3/discord-rpc-activity-switcher \
  --dry-run
```

Send it to Discord by removing `--dry-run`.

## Profile Config

Copy [examples/rpc-profiles.json](examples/rpc-profiles.json), set `client_id`, and run:

```bash
discord-rpc-switcher switch coding --config examples/rpc-profiles.json
```

Example profile:

```json
{
  "client_id": "YOUR_DISCORD_APPLICATION_CLIENT_ID",
  "profiles": {
    "coding": {
      "details": "Building a side project",
      "state": "Python CLI",
      "activity_type": "playing",
      "large_image": "terminal",
      "large_text": "Terminal"
    }
  }
}
```

## Supported Fields

| Field | Description |
| --- | --- |
| `details` | Top activity text |
| `state` | Secondary activity text |
| `activity_type` | `playing`, `listening`, `watching`, or `competing` |
| `start_timestamp`, `end_timestamp` | Unix timestamps |
| `large_image`, `small_image` | Asset keys from the Discord Developer Portal |
| `large_text`, `small_text` | Asset tooltips |
| `party_id`, `party_size`, `party_max` | Party metadata |
| `buttons` | Up to two label + URL buttons |

## Safety And Privacy

This tool talks only to the local Discord Desktop IPC endpoint. It does not use user tokens, bot tokens, account automation, gateway sessions, or the public Discord REST API.

Rich Presence data appears on your Discord profile when activity sharing is enabled. Use a test application and private account while experimenting.

## Docs

- [Discord setup](docs/discord-setup.md)
- [IPC notes](docs/ipc-notes.md)
- Discord docs: [RPC](https://docs.discord.com/developers/topics/rpc), [Rich Presence](https://docs.discord.com/developers/platform/rich-presence)

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests
discord-rpc-switcher switch coding --config examples/rpc-profiles.json --dry-run
```

## License

MIT
