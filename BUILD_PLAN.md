# Viewdeck build plan

## Goal

YouTube as a desktop app on Windows and Linux Mint 21 and newer, with a TV look,
accounts inside the app, and touchscreen support.

## Design

A PySide6 window with Qt WebEngine loads `youtube.com/tv` and identifies itself
as a TV app, as VacuumTube does. YouTube's TV interface provides code sign-in,
account switching and arrow-key navigation. No Google API setup is needed.

## Program outline

| File | Job |
|---|---|
| `run.py` | Starts the app; `--smoke-test` for CI |
| `viewdeck/ui.py` | Window, menus, full screen |
| `viewdeck/tv.py`, `tv.js` | TV identity and additions to the page |
| `viewdeck/external.py` | Opens links in the system browser |
| `viewdeck/theme.py`, `touch.py` | Look and touch layout |
| `viewdeck/helpview.py`, `config.py` | Help window and settings |

## To test on real YouTube

- [ ] Home screen loads and video plays
- [ ] Code sign-in, account switching, still signed in after restart
- [ ] Arrow keys, F11 and Esc
- [ ] Windows installer
- [ ] Touchscreen laptop

## Before public release

- [ ] Third-party licence texts (see `THIRD_PARTY.md`)
- [ ] Decide whether the unofficial TV method is acceptable: it may breach
      YouTube's terms
