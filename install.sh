#!/usr/bin/env bash
set -euo pipefail

if [[ ${EUID} -eq 0 ]]; then
    echo "Do not run this script as root. makepkg must run as a regular user." >&2
    exit 1
fi

if ! command -v pacman >/dev/null 2>&1 || ! command -v makepkg >/dev/null 2>&1; then
    echo "This installer requires Arch Linux (or an Arch-based distribution) with pacman and makepkg." >&2
    exit 1
fi

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "${script_dir}"

if [[ ! -f PKGBUILD ]]; then
    echo "PKGBUILD not found next to install.sh" >&2
    exit 1
fi

echo "Installing build dependencies..."
sudo pacman -S --needed -- base-devel libarchive

echo "Building and installing asklink-bin..."
makepkg --syncdeps --install --cleanbuild --force

echo "AskLink installation finished."
