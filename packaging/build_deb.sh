#!/usr/bin/env bash
# Usage: packaging/build_deb.sh VERSION   (run after PyInstaller)
set -euo pipefail
VERSION="${1:?version required}"
cd "$(dirname "$0")/.."
test -x dist/Viewdeck/Viewdeck

ROOT="$(mktemp -d)"
trap 'rm -rf "$ROOT"' EXIT
chmod 755 "$ROOT"
mkdir -p "$ROOT/DEBIAN" "$ROOT/opt/viewdeck" "$ROOT/usr/bin" \
  "$ROOT/usr/share/applications" "$ROOT/usr/share/icons/hicolor/256x256/apps"
cp -a dist/Viewdeck/. "$ROOT/opt/viewdeck/"
install -D -m 644 LICENSE "$ROOT/usr/share/doc/viewdeck/copyright"
ln -s /opt/viewdeck/Viewdeck "$ROOT/usr/bin/viewdeck"
install -m 644 packaging/viewdeck.desktop "$ROOT/usr/share/applications/viewdeck.desktop"
install -m 644 assets/viewdeck.png "$ROOT/usr/share/icons/hicolor/256x256/apps/viewdeck.png"

DEFAULT_MAINTAINER="O'niel Cole <oniel_cole@yahoo.com>"
MAINTAINER="${MAINTAINER:-$DEFAULT_MAINTAINER}"
cat > "$ROOT/DEBIAN/control" <<EOF
Package: viewdeck
Version: $VERSION
Section: video
Priority: optional
Architecture: amd64
Maintainer: $MAINTAINER
Depends: libc6 (>= 2.35), libegl1, libgl1, libfontconfig1, libglib2.0-0 | libglib2.0-0t64, libdbus-1-3, libnss3, libnspr4, libxkbcommon0, libxkbcommon-x11-0, libxkbfile1, libxcb-cursor0, libxcb-icccm4, libxcb-image0, libxcb-keysyms1, libxcb-render-util0, libxcb-shape0, libxcb-xinerama0, libxcomposite1, libxdamage1, libxrandr2, libxtst6, libasound2 | libasound2t64
Recommends: gnome-keyring
Description: Desktop client built on YouTube API Services
 Browse subscriptions and playlists and watch videos with several accounts.
EOF

mkdir -p dist/installers
dpkg-deb --root-owner-group --build "$ROOT" "dist/installers/viewdeck_${VERSION}_amd64.deb"
