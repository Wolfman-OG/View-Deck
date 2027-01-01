# Building Viewdeck for Windows (.exe)

For 64-bit Windows 10 or 11.

## Option A: let GitHub build it (nothing to install)

1. Open <https://github.com/Wolfman-OG/View-Deck> and choose **Actions**.
2. Open the newest successful **Build installers** run.
3. Under **Artifacts**, download **installer-Windows** and unzip it.

A build starts for each push to `main` and each pull request update.

## Option B: build on your computer

### 1. Install the tools (once)

Install **Node.js 24** from <https://nodejs.org> and **Git** from
<https://git-scm.com>. Then open a new PowerShell window.

### 2. Get the code

    git clone https://github.com/Wolfman-OG/View-Deck.git
    cd View-Deck
    git checkout mint21-build

Skip the last line once that branch has been merged into `main`.

### 3. Build

    npm ci
    npm test
    npm run build:windows

The installer is `dist\Viewdeck-Setup-<version>.exe`.

### 4. Install and run

Double-click the installer. It is not code-signed, so Windows SmartScreen may
warn you: choose **More info > Run anyway**.

Uninstall from **Settings > Apps > Installed apps**.

## Run without building

    npm start

## If the build fails

- **PowerShell says scripts are disabled (`npm.ps1`):** use `npm.cmd` instead of
  `npm`, or run the commands in Command Prompt.
- **"Cannot create symbolic link":** turn on **Developer Mode** in Windows
  settings, then build again.
- **Download errors:** the first build downloads Electron and packaging tools.
  Check your connection and run it again.


## Publish a release

1. Set `version` in `package.json` (and in `package-lock.json`: run
   `npm version <number> --no-git-tag-version`).
2. On GitHub, choose **Releases > Draft a new release**.
3. Create a tag such as `v0.4.0` on the branch you are releasing, then publish.

GitHub builds both installers and attaches them to that release.

See also [BUILD_LINUX.md](BUILD_LINUX.md).
