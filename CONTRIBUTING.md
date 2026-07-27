# Contributing

Before opening an issue, read `docs/TROUBLESHOOTING.md`, run `SELF_TEST.py`, and sanitize screenshots and logs.

Development setup:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python SELF_TEST.py
python PvZVSBot.py
```

Pull requests should preserve territory boundaries, update tests and documentation, and avoid game files, copyrighted assets, credentials, and personal data.
