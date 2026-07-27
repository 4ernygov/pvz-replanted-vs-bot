# PvZ Replanted VS Bot

An unofficial Windows computer-vision bot for **Plants vs. Zombies: Replanted VS Mode**.

The bot captures the screen, evaluates a 5×9 board, displays a click-through HUD, and controls the mouse and keyboard through native Windows APIs. It can play either side with separate plant and zombie strategies.

**Current release: v0.1.0**

> This project is experimental. It does not read or modify game memory.

## Highlights

- Native click-through Windows HUD
- Plant and zombie modes
- Resource auto-collection with `Space` every 3–5 seconds for both sides
- Minimum of three Sunflowers
- Baseline Peashooter defense across all five lanes
- Lane-threat detection with 13-second threat memory
- Grave priority: column 9, then 8, then 7
- Smooth mouse movement
- Test mode with no real clicks
- Logs, diagnostics, and screenshots
- Local Windows build script
- GitHub Actions Windows build workflow

## Default environment

- Windows 10 or Windows 11
- Python 3.12 x64 for local builds
- Borderless 1920×1080 game mode
- Game process: `Replanted.exe`
- Board: 5 rows × 9 columns
- Plant territory: columns 1–6
- Zombie territory: columns 7–9

## Quick start

1. Run `BUILD_WINDOWS.cmd`.
2. Wait for `SELF TEST PASSED` and `BUILD COMPLETED`.
3. Open `release`.
4. Start the game and enter VS Mode.
5. Leave the board empty.
6. Run `START_BOT.cmd`.
7. Press `Ctrl+Shift+F6`.
8. Verify the bot in test mode.
9. Press `Ctrl+Shift+F11` to enable live input.

Read the complete [User Guide](docs/USER_GUIDE.md).

## Hotkeys

| Hotkey | Action |
|---|---|
| `Ctrl+Shift+F6` | Capture the empty-board baseline |
| `Ctrl+Shift+F7` | Toggle resource auto-collection |
| `Ctrl+Shift+F8` | Start or pause |
| `Ctrl+Shift+F9` | Switch plants / zombies |
| `Ctrl+Shift+F10` | Hide or show the HUD |
| `Ctrl+Shift+F11` | Switch test mode / live input |
| `Ctrl+Shift+S` | Save a diagnostic screenshot |
| `Ctrl+Shift+Q` | Exit |

## Strategy

### Plants

- Respond to active threats before routine development.
- Maintain at least three Sunflowers.
- Prioritize bottom, top, and middle lanes for the first three Sunflowers.
- Try to place a Peashooter in every lane.
- Escalate with Wall-nut, Potato Mine, Jalapeno, Squash, and extra Peashooters.

### Zombies

- Place Graves before normal attackers whenever the Grave card is ready.
- Fill column 9 first, then 8, then 7.
- Attack weak lanes while Grave placement is unavailable.

## Documentation

- [User Guide](docs/USER_GUIDE.md)
- [Configuration](docs/CONFIGURATION.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [GitHub Publishing Guide](docs/GITHUB_PUBLISHING.md)
- [Changelog](CHANGELOG.md)
- [Contributing](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)

## Disclaimer

This is an unofficial fan-made automation project. It is not affiliated with, endorsed by, or sponsored by Electronic Arts, PopCap Games, or the developers and publishers of Plants vs. Zombies: Replanted.

## License

MIT. See [LICENSE](LICENSE).
