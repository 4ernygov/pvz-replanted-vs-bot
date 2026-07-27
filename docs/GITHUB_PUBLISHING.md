# GitHub Publishing Guide

## Recommended repository

**Name**

```text
pvz-replanted-vs-bot
```

**Title**

```text
PvZ Replanted VS Bot
```

**Description**

```text
Unofficial Windows computer-vision bot for Plants vs. Zombies: Replanted VS Mode, with plant/zombie strategies, a native HUD, and configurable input automation.
```

**Topics**

```text
python
opencv
computer-vision
windows
automation
pyinstaller
game-bot
hud
plants-vs-zombies
```

## Create the repository

Create a new empty repository named `pvz-replanted-vs-bot`. Do not initialize it with another README, `.gitignore`, or license because those files are included here.

## Push with Git

Open PowerShell in the project folder:

```powershell
git init
git add .
git commit -m "Initial public release v0.1.0"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/pvz-replanted-vs-bot.git
git push -u origin main
```

Replace `YOUR_USERNAME`.

## Push with GitHub CLI

```powershell
git init
git add .
git commit -m "Initial public release v0.1.0"
git branch -M main
gh repo create pvz-replanted-vs-bot --public --source=. --remote=origin --push
```

Use `--private` instead of `--public` when needed.

## First release

- Tag: `v0.1.0`
- Title: `PvZ Replanted VS Bot v0.1.0`
- Notes: copy `RELEASE_NOTES_v0.1.0.md`
- Asset: upload the Windows ZIP generated locally or by GitHub Actions

## GitHub Actions

The included Windows workflow builds the executables and uploads a ZIP artifact. Open the Actions tab and select `Windows build`.
