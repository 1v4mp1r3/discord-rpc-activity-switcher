# v0.1.0 - Discord RPC Activity Switcher

Initial release.

## Highlights

- Pure Python CLI for Discord Rich Presence profile switching.
- Local Discord RPC IPC protocol encoder/decoder.
- `send`, `switch`, `clear`, and `doctor` commands.
- JSON profile config with reusable named activities.
- Dry-run mode for CI and safe payload inspection.
- Cross-platform IPC endpoint discovery.
- Unit tests and GitHub Actions matrix for Ubuntu and Windows.

## Smoke Test

```bash
python -m pip install -e .
python -m unittest discover -s tests
discord-rpc-switcher switch coding --config examples/rpc-profiles.json --dry-run
```
