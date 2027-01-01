# Building Viewdeck for Linux (.deb)

For Linux Mint 21 or newer, 64-bit Intel/AMD.

## Option A: let GitHub build it (nothing to install)

1. Open <https://github.com/Wolfman-OG/View-Deck> and choose **Actions**.
2. Open the newest successful **Build installers** run.
3. Under **Artifacts**, download **installer-Linux** and unzip it.

A build starts for each push to `main` and each pull request update.

## Option B: build on your computer

### 1. Install the tools (once)

    sudo apt update
    sudo apt install git curl
    curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.41.0/install.sh | bash

Close the terminal, open a new one, then:

    nvm install 24

Mint's own `nodejs` package may be too old, so use nvm.

### 2. Get the code

    git clone https://github.com/Wolfman-OG/View-Deck.git
    cd View-Deck
    git checkout mint21-build

Skip the last line once that branch has been merged into `main`.

### 3. Build

    npm ci
    npm test
    npm run build:linux

The installer is `dist/viewdeck_<version>_amd64.deb`.

### 4. Install and run

    sudo apt install ./dist/viewdeck_*_amd64.deb
    viewdeck

Uninstall with `sudo apt remove viewdeck`.

## Run without building

    npm start

If it stops with a "SUID sandbox helper" error:

    sudo chown root:root node_modules/electron/dist/chrome-sandbox
    sudo chmod 4755 node_modules/electron/dist/chrome-sandbox

## If the build fails

- **`npm ci` fails:** check `node --version` shows v24.
- **Download errors:** the first build downloads Electron and packaging tools.
  Check your connection and run it again.


## Publish a release

1. Set `version` in `package.json` (and in `package-lock.json`: run
   `npm version <number> --no-git-tag-version`).
2. On GitHub, choose **Releases > Draft a new release**.
3. Create a tag such as `v0.4.0` on the branch you are releasing, then publish.

GitHub builds both installers and attaches them to that release.

See also [BUILD_WINDOWS.md](BUILD_WINDOWS.md).
