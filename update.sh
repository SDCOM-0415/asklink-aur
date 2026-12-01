#!/usr/bin/env bash
# 从官方 API 更新本地打包脚本，然后构建并安装。
set -euo pipefail

if [[ ${EUID} -eq 0 ]]; then
    echo "请使用普通用户运行，不要使用 root。" >&2
    exit 1
fi

if ! command -v pacman >/dev/null 2>&1 || ! command -v makepkg >/dev/null 2>&1; then
    echo "需要 Arch Linux（或其衍生发行版）和 makepkg。" >&2
    exit 1
fi
if ! command -v python3 >/dev/null 2>&1; then
    echo "需要 Python 3，请执行：sudo pacman -S python" >&2
    exit 1
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
sudo pacman -S --needed -- base-devel libarchive python
python3 scripts/update.py
makepkg --printsrcinfo > .SRCINFO
makepkg --syncdeps --install --cleanbuild --force
echo "AskLink 已根据最新打包配置构建并安装完成。"
