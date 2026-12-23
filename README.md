# Viewdeck

A Python (PySide6) desktop app for YouTube. It opens on youtube.com with no
account needed; added accounts get a library view using the official API. Installers: Windows `.exe`, Linux `.deb`.

See [HELP.md](HELP.md), [BUILD_PLAN.md](BUILD_PLAN.md), [LICENSE](LICENSE) and
[THIRD_PARTY.md](THIRD_PARTY.md).

## 1. Create the Google OAuth client

1. In https://console.cloud.google.com create a project.
2. Enable **YouTube Data API v3**.
3. Configure the OAuth consent screen (External) with the scopes `openid`,
   `email`, `profile` and `youtube.readonly`. Add yourself as a test user.
4. Create credentials > OAuth client ID > **Desktop app**, and download the JSON.

## 2. Run from source

    python -m venv .venv
    . .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python run.py

Then use **Account > Import OAuth client file** and **Add account**.

## 3. Build on GitHub

1. Push this folder to a repository (`git init`, `git add .`, commit, push to `main`).
2. In Settings > Secrets and variables > Actions, add `GOOGLE_CLIENT_ID` and
   `GOOGLE_CLIENT_SECRET`.
3. Each push builds both installers (see the Actions tab, "Artifacts").
4. To publish a release, set `__version__` in `viewdeck/__init__.py`, then
   `git tag v0.1.0 && git push origin v0.1.0`.

A desktop client secret ships inside the installer and can be extracted, so
Google does not treat it as confidential. Still keep it out of the repository.

Install on Linux Mint by double-clicking the `.deb`, or
`sudo apt install ./viewdeck_*.deb`. The unsigned Windows installer shows a
SmartScreen warning ("More info" > "Run anyway").

## Touchscreens

**View > Touch mode** has Automatic (default), On and Off. Automatic turns on
larger controls, wider panel dividers and swipe scrolling when the system reports
a touchscreen. It is checked at startup and when you change the setting.

## Before a public release

- **Test users only until verified.** In "Testing" status, sign-ins expire after
  7 days. `youtube.readonly` is a sensitive scope, so publishing needs Google's
  OAuth verification: a homepage, a hosted privacy policy and a verified domain.
- **Quota is shared by all your users.** Default: 100 searches per day and 10,000
  units for other calls. Request more through YouTube's audit form.
- **Value beyond YouTube.** YouTube's developer policies restrict apps that only
  replicate its own experience. Expect to justify this in the audit.
- **Branding.** Add the official "Developed with YouTube" logo from YouTube's
  branding page, and keep "YouTube"/"YT" out of the app name.
- Set your own `APP_ID` in `viewdeck/__init__.py`.

## Limits

- No personalised Home feed: the API does not provide it.
- Playback uses the embedded player. It is not signed in to the selected account,
  so ads can show even with Premium, and views are not added to that account.
- Some videos forbid embedding. The PyPI build of Qt WebEngine lacks H.264/AAC,
  so some videos or live streams may not play.
- Linux builds run in Ubuntu 22.04, for Mint 21 and newer. Ubuntu 22.04 leaves
  standard support in 2027, so plan to move to a newer base.
- Do not add downloading, ad blocking or background-only playback: the API terms
  forbid them.
