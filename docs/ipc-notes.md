# IPC Notes

Discord Desktop exposes local IPC endpoints named `discord-ipc-0` through `discord-ipc-9`.

This project:

- searches common platform IPC locations;
- sends the v1 local RPC handshake;
- writes a `SET_ACTIVITY` command;
- supports a clear command by sending `SET_ACTIVITY` without an activity payload;
- never asks for a user token or bot token.

On Windows, the CLI checks named pipes under `\\?\pipe\discord-ipc-N`.

On Linux and macOS, it checks common runtime and temp directories such as `$XDG_RUNTIME_DIR`, `$TMPDIR`, `/tmp`, and `/var/tmp`.
