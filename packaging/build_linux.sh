#!/usr/bin/env bash
# Builds and checks the .deb inside an Ubuntu 22.04 container (glibc 2.35), so it
# installs on Linux Mint 21 and newer. Run from the project root:
#   docker run --rm -v "$PWD:/src" -w /src ubuntu:22.04 bash packaging/build_linux.sh
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y python3 python3-venv libpython3.10 binutils xvfb xauth \
  libegl1 libgl1 libfontconfig1 libglib2.0-0 libdbus-1-3 libnss3 libnspr4 libasound2 \
  libxkbcommon0 libxkbcommon-x11-0 libxkbfile1 libxcb-cursor0 libxcb-icccm4 libxcb-image0 \
  libxcb-keysyms1 libxcb-render-util0 libxcb-shape0 libxcb-xinerama0 libxcomposite1 \
  libxdamage1 libxrandr2 libxtst6

python3 -m venv /tmp/venv
. /tmp/venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt pyinstaller pytest

export PYTHONDONTWRITEBYTECODE=1
QT_QPA_PLATFORM=offscreen python -m pytest -q -p no:cacheprovider
VERSION="$(python -c 'import viewdeck; print(viewdeck.__version__)')"
python scripts/make_icons.py
python scripts/build.py
bash packaging/build_deb.sh "$VERSION"

# The smoke test runs as root in a container, where Chromium's sandbox cannot.
apt-get install -y --no-install-recommends ./dist/installers/*.deb
QTWEBENGINE_CHROMIUM_FLAGS=--no-sandbox timeout 120 xvfb-run -a viewdeck --smoke-test
