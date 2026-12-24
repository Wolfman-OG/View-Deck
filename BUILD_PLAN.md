# Viewdeck build plan

## Goal

Watch YouTube in its own app window, with or without an account, on Windows and
Linux Mint 21 and newer, including touchscreen laptops.

## Design

Viewdeck (PySide6) picks an account and starts an installed Chromium-based
browser in app mode, with that account's own profile folder. Sign-in happens on
YouTube itself, so no Google API or OAuth setup is needed. Arrow-key navigation
uses the browser's spatial navigation option.

## Program outline

| File | Job |
|---|---|
| `run.py` | Starts the app and opens YouTube |
| `viewdeck/ui.py` | Account list and menus |
| `viewdeck/profiles.py` | Accounts and their profile folders |
| `viewdeck/browser.py` | Finds and starts the browser |
| `viewdeck/theme.py`, `touch.py` | Look and touch layout |
| `viewdeck/helpview.py`, `config.py` | Help window and settings |

## To test

- [ ] Sign in, switch accounts and play video on Linux Mint
- [ ] Arrow keys, full screen and Esc on real YouTube
- [ ] Windows installer
- [ ] Touchscreen laptop

## Before public release

- [ ] Third-party licence texts (see `THIRD_PARTY.md`)
