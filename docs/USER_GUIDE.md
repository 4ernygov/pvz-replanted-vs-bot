# User Guide

## Requirements

- Windows 10 or Windows 11
- Python 3.12 x64
- Borderless 1920×1080 is recommended
- Game process: `Replanted.exe`

Run the game and bot with the same privilege level.

## Build

Run:

```bat
BUILD_WINDOWS.cmd
```

A successful build prints:

```text
SELF TEST PASSED
BUILD COMPLETED
```

The executables are placed in `release`.

## First run

1. Launch the game.
2. Select borderless 1920×1080.
3. Enter VS Mode.
4. Start a match.
5. Leave the board completely empty.
6. Run `release\START_BOT.cmd`.
7. Press `Ctrl+Shift+F6` to capture the baseline.

Recalibrate after changing resolution, display scaling, game-window position, or card layout.

## Test mode

Live input is disabled at startup. Confirm that:

- plant targets remain in columns 1–6;
- zombie targets remain in columns 7–9;
- the HUD shows the correct side;
- the target cell matches the intended action.

## Live input

Press:

```text
Ctrl+Shift+F11
```

The HUD should show:

```text
LIVE INPUT
Game found: YES
Focused: YES
Bot: RUNNING
```

## Side selection

Press `Ctrl+Shift+F9`.

Resource collection with Space works for both plants and zombies.

## Resource collection

The bot sends Space through Windows `SendInput` every 3–5 seconds. The HUD counter increases only after Windows accepts the input.

Toggle it with `Ctrl+Shift+F7`.

## Exit

Press `Ctrl+Shift+Q`.
