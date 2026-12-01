#!/usr/bin/env bash
# Update the local recipe from the official API, then build and install it.
set -euo pipefail

if [[ ${EUID} -eq 0 ]]; then
    echo "Run as a normal user, not root." >&2
    exit 1
fi

if ! command -v pacman >/dev/null 2>&1 || ! command -v makepkg >/dev/null 2>&1; then
    echo "Arch Linux and makepkg are required." >&2
    exit 1
fi
if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 is required. Install it with: sudo pacman -S python" >&2
    exit 1
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
sudo pacman -S --needed -- base-devel libarchive python
python3 scripts/update.py
makepkg --printsrcinfo > .SRCINFO
makepkg --syncdeps --install --cleanbuild --force
echo "AskLink was built and installed from the latest recipe."
