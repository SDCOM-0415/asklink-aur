#!/usr/bin/env bash
set -euo pipefail

if [[ ${EUID} -eq 0 ]]; then
    echo "请使用普通用户运行此脚本，makepkg 不能以 root 身份运行。" >&2
    exit 1
fi

if ! command -v pacman >/dev/null 2>&1 || ! command -v makepkg >/dev/null 2>&1; then
    echo "此安装脚本需要 Arch Linux（或其衍生发行版），并且必须安装 pacman 和 makepkg。" >&2
    exit 1
fi

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "${script_dir}"

if [[ ! -f PKGBUILD ]]; then
    echo "在 install.sh 所在目录中未找到 PKGBUILD。" >&2
    exit 1
fi

echo "正在安装构建依赖……"
sudo pacman -S --needed -- base-devel libarchive

echo "正在构建并安装 asklink-aur……"
makepkg --syncdeps --install --cleanbuild --force

echo "AskLink 安装完成。"
