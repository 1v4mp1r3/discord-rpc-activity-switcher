# Discord Setup

1. Open the Discord Developer Portal.
2. Create an application and copy its application/client ID.
3. Open Rich Presence assets for that application and upload any image keys you want to reference, such as `terminal`, `python`, or `docs`.
4. Keep Discord Desktop running on the same machine as this CLI.
5. Run a dry-run first:

```bash
discord-rpc-switcher switch coding --config examples/rpc-profiles.json --dry-run
```

Then replace `YOUR_DISCORD_APPLICATION_CLIENT_ID` in the config and run without `--dry-run`.

The app name shown by Discord is the application name from the Developer Portal. Rich Presence fields can set details, state, timestamps, assets, party size, buttons, and supported activity type values.
