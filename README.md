# Viewdeck

A small Python (PySide6) app that opens YouTube in its own window, with a
separate browser profile for each account. Installers: Windows `.exe`, Linux
`.deb` (Mint 21 and newer).

No Google Cloud project, API key or secrets are needed.

See [HELP.md](HELP.md), [BUILD_PLAN.md](BUILD_PLAN.md), [LICENSE](LICENSE) and
[THIRD_PARTY.md](THIRD_PARTY.md).

## Requirement

Chromium, Google Chrome or Microsoft Edge.

## Run from source

    python -m venv .venv
    . .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python run.py

## Build on GitHub

Each push to `main` or a pull request builds both installers (Actions tab,
"Artifacts"). To publish a release, set `__version__` in `viewdeck/__init__.py`,
then push a matching tag such as `v0.2.0`.

The unsigned Windows installer shows a SmartScreen warning ("More info" >
"Run anyway").

Keep "YouTube" and "YT" out of the app name. Do not add downloading or ad
blocking; YouTube's terms forbid them.
