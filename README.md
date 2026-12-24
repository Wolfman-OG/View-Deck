# Viewdeck

A Python (PySide6) app that shows YouTube's TV interface in its own window:
sign in with a code, switch accounts, browse with arrow keys, watch full screen.
Installers: Windows `.exe`, Linux `.deb` (Mint 21 and newer).

No other browser, Google Cloud project, API key or secrets are needed.

The method comes from [VacuumTube](https://github.com/shy1132/VacuumTube). It is
unofficial: YouTube can change or block it at any time.

See [HELP.md](HELP.md), [BUILD_PLAN.md](BUILD_PLAN.md), [PRIVACY.md](PRIVACY.md),
[LICENSE](LICENSE) and [THIRD_PARTY.md](THIRD_PARTY.md).

## Run from source

    python -m venv .venv
    . .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python run.py

## Build on GitHub

Each push to `main` or a pull request builds both installers (Actions tab,
"Artifacts"). To publish a release, set `__version__` in `viewdeck/__init__.py`,
then push a matching tag such as `v0.3.0`.

The unsigned Windows installer shows a SmartScreen warning ("More info" >
"Run anyway").

Keep "YouTube" and "YT" out of the app name. Do not add downloading or ad
blocking; YouTube's terms forbid them.
