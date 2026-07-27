# Troubleshooting

## HUD does not appear

Run `release\START_DEBUG.cmd`, then `release\START_DIAGNOSTICS.cmd`.

Check `PvZVSBot.log` and `DIAGNOSTICS.txt`.

## Game found: NO

Confirm the process is named `Replanted.exe`.

## Focused: NO

Click inside the game window. The game and bot should use the same privilege level.

## Space counter does not increase

Confirm:

- bot is running;
- live input is enabled;
- resource collection is enabled;
- the game is focused.

The log should show a Space event using either `scan-code` or `virtual-key`.

## Wrong cells

Use borderless 1920×1080, leave the board empty, and press `Ctrl+Shift+F6`.

## Too many occupied cells

Increase `occupancy_threshold`.

## Visible objects are missed

Decrease `occupancy_threshold` gradually.

## Zombies are ignored

Lower the weak, medium, and strong threat thresholds in small steps. Save a diagnostic screenshot with `Ctrl+Shift+S`.

## Bug reports

Include the version, Windows version, game mode, side, sanitized log, diagnostics report, and reproduction steps.
