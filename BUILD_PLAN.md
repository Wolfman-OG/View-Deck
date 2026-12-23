# Viewdeck build plan

## Goal

A desktop app to browse and watch YouTube with one or several accounts, on
Windows and Linux Mint 21 and newer, including touchscreen laptops.

## Design

| Part | Choice |
|---|---|
| Language and GUI | Python 3.13, PySide6 |
| Sign-in | OAuth 2.0 in the system browser, loopback redirect and PKCE |
| Data | YouTube Data API v3, read-only |
| Guest watching | youtube.com in Qt WebEngine, signed out |
| Library playback | Official embedded player |
| Secrets | Refresh tokens in the system keyring |
| Packaging | PyInstaller, then Inno Setup (`.exe`) and `dpkg-deb` (`.deb`) |
| Build server | GitHub Actions |

## Program outline

| File | Job |
|---|---|
| `run.py` | Starts the app |
| `viewdeck/ui.py` | Main window, navigation, account switching |
| `viewdeck/auth.py` | Sign-in, token refresh, revocation |
| `viewdeck/accounts.py` | Account list and tokens |
| `viewdeck/api.py` | API calls and result clean-up |
| `viewdeck/web.py` | The youtube.com view |
| `viewdeck/player.py` | Embedded player |
| `viewdeck/theme.py` | System, light and dark themes |
| `viewdeck/touch.py` | Touch detection and layout |
| `viewdeck/helpview.py` | In-app help window |
| `viewdeck/config.py` | Settings and OAuth client |
| `viewdeck/workers.py` | Background tasks |

Flow: the UI asks `accounts` for a token, `api` fetches a list on a background
thread, the UI shows it, and a selected video opens in `player`.

## Status

- [x] Multiple accounts and switching
- [x] Subscriptions, playlists, liked, popular, search
- [x] Light and dark themes
- [x] Touch mode, automatic with manual override
- [x] Help, licence and privacy policy files
- [x] Unit tests; `.deb` built and launched on Ubuntu 24.04
- [ ] Test sign-in and playback with a real Google account
- [ ] Run the GitHub workflow and test the Windows installer
- [ ] Test on a Linux Mint laptop and a touchscreen
- [x] Watch without an account
- [x] Dark TV-style look
- [x] Full screen, Esc to exit

## Before public release

- [ ] Google OAuth verification (homepage, hosted privacy policy, domain)
- [ ] YouTube API audit and quota increase
- [ ] "Developed with YouTube" logo
- [x] Contact email in `PRIVACY.md`
- [ ] Your own `APP_ID` in `viewdeck/__init__.py`
- [ ] Third-party licence texts (see `THIRD_PARTY.md`)
