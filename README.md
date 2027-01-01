# Viewdeck

YouTube's TV interface as a desktop app for Linux (`.deb`) and Windows (`.exe`),
built on [VacuumTube](https://github.com/shy1132/VacuumTube) with Electron.

It is unofficial: YouTube could block it at any time, and using it may breach
YouTube's terms. It does not block ads or skip sponsor segments.

See [HELP.md](HELP.md), [PRIVACY.md](PRIVACY.md) and [BUILD_PLAN.md](BUILD_PLAN.md).

## Run from source

    npm ci
    npm start

## Build

Pushes to `main` and pull requests build both installers (Actions tab,
"Artifacts"). A `v*` tag also publishes a release.

## License

Copyright (c) 2026-2027 O'niel Cole <oniel_cole@yahoo.com> (https://github.com/Wolfman-OG/View-Deck)

Free for noncommercial use under [PolyForm Noncommercial 1.0.0](LICENSE).
Commercial use needs a paid license: oniel_cole@yahoo.com. Code from VacuumTube
remains under its MIT license, see [NOTICE](NOTICE).
