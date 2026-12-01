#!/usr/bin/env bash
# 从 GitHub 拉取最新打包配置，然后构建并安装 AskLink。
set -euo pipefail

if [[ ${EUID} -eq 0 ]]; then
    echo "请使用普通用户运行，不要使用 root。" >&2
    exit 1
fi

if ! command -v pacman >/dev/null 2>&1 || ! command -v makepkg >/dev/null 2>&1; then
    echo "需要 Arch Linux（或其衍生发行版）和 makepkg。" >&2
    exit 1
fi

if ! command -v git >/dev/null 2>&1; then
    echo "未找到 Git，请先执行：sudo pacman -S git" >&2
    exit 1
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [[ ! -f .git ]] && [[ ! -d .git ]]; then
    echo "当前目录不是 Git 克隆仓库，请先使用 git clone 获取仓库。" >&2
    exit 1
fi

echo "正在从 GitHub 拉取仓库最新内容……"
if ! git pull --ff-only; then
    echo "Git 拉取失败，已停止更新。请检查网络、分支状态或本地未提交的修改。" >&2
    exit 1
fi

if [[ ! -f PKGBUILD ]]; then
    echo "仓库中未找到 PKGBUILD，无法继续安装。" >&2
    exit 1
fi

echo "已同步 GitHub 上的打包配置，开始构建和安装 AskLink……"
sudo pacman -S --needed -- base-devel libarchive
makepkg --syncdeps --install --cleanbuild --force
echo "AskLink 已根据 GitHub 仓库中的最新打包配置安装完成。"
