# AskLink for Arch Linux

本项目为 **AskLink Remote** 提供适用于 Arch Linux 及其衍生发行版的非官方二进制打包脚本（`PKGBUILD`）。它使用上游官方发布的 Debian 安装包（`.deb`），重新打包为可由 `pacman` 管理的 Arch Linux 软件包。

> **说明：** 本仓库托管于 GitHub，用于本地构建和安装，**目前并未发布至 AUR**，也不隶属于 AskLink 官方。

## 项目信息

| 项目 | 内容 |
| --- | --- |
| 软件包名称 | `asklink-bin` |
| 当前仓库初始版本 | `4.3.9.3-1`（后续由自动更新程序维护，以 `PKGBUILD` 为准） |
| 支持架构 | `x86_64`、`aarch64` |
| 官方网站 | https://www.asklink.com |
| 版本查询接口 | https://api.asklink.com/download/info?osType=LINUX |

## 安装

在 Arch Linux 或兼容的衍生发行版上，使用**普通用户**执行：

```bash
sudo pacman -S --needed git
git clone https://github.com/SDCOM-0415/asklink-aur.git
cd asklink-aur
bash install.sh
```

`install.sh` 会安装打包所需的 `base-devel`、`libarchive`，然后使用 `makepkg` 下载官方安装包、构建软件包并通过 `pacman` 安装。

**不要使用 `sudo bash install.sh`**：`makepkg` 必须由普通用户运行，脚本会在需要安装系统依赖时自行调用 `sudo`。

也可以手动构建：

```bash
sudo pacman -S --needed base-devel libarchive
makepkg -si
```

## 更新 AskLink

### 方式一：使用 GitHub 仓库已更新的打包脚本

```bash
cd asklink-aur
git pull --ff-only
bash install.sh
```

该方式使用仓库已提交的 `PKGBUILD`，适合跟随 GitHub Actions 的每日更新。

### 方式二：本地实时检查官方新版本（推荐）

```bash
cd asklink-aur
bash update.sh
```

该脚本会执行以下操作：

1. 先执行 `git pull --ff-only`，同步 GitHub 仓库最新内容。
2. 调用 AskLink 官方 Linux 版本查询接口。
3. 读取 `data.version`、`data.urlMap["x86-deb"]` 和 `data.urlMap["ARM-deb"]`。
4. 检查下载地址及版本信息；不会自动降级到较旧版本。
5. 在版本、下载地址变化或校验值缺失时，下载相应的 `.deb` 文件并计算 SHA-256。
6. 更新本地 `PKGBUILD`，重新生成 `.SRCINFO`。
7. 通过 `makepkg` 构建并安装软件包。

`git pull --ff-only` 不会强制覆盖本地修改；如果本地文件与远程更新发生冲突，脚本会停止并提示检查。请在原始 `git clone` 的仓库目录中运行。\n\n本地更新产生的文件修改**不会自动推送到 GitHub**。运行前请确保已安装 Python 3，脚本也会尝试通过 `pacman` 安装所需依赖。

### 卸载

```bash
sudo pacman -Rns asklink-bin
```

## GitHub Actions 每日自动检查

本仓库配置了 [自动更新工作流](.github/workflows/update.yml)，计划于**每天北京时间 08:00（UTC 00:00）**检查 AskLink 最新版本。北京时间与新加坡时间均为 UTC+8。

自动检查流程：

1. 请求官方版本 API，读取版本号和两种架构的 Debian 下载地址。
2. 比较远程信息与当前 `PKGBUILD`，跳过降级。
3. 需要更新时下载官方文件并计算 SHA-256，不再依赖手动猜测下载路径。
4. 在 Arch Linux 容器中使用 `makepkg --printsrcinfo` 重新生成 `.SRCINFO`。
5. 若 `PKGBUILD` 或 `.SRCINFO` 有变化，则由 GitHub Actions 自动提交并推送；没有变化则不创建提交。

也可打开仓库的 **Actions → Check AskLink updates → Run workflow** 手动触发检查。

> GitHub Actions 的定时任务可能因平台调度而延迟，08:00 是计划触发时间，并非精确执行时间。

### 首次启用时的权限检查

请前往仓库 **Settings → Actions → General → Workflow permissions**，确认允许 **Read and write permissions**，或以其他方式确保工作流拥有 `contents: write` 权限。如果仓库配置了分支保护规则或组织级限制，还需要允许工作流推送提交。

首次成功运行时，即使上游仍为 `4.3.9.3`，更新程序也会尝试将原先的下载地址替换为 API 返回的真实地址，并将 `SKIP` 校验值替换为计算得到的 SHA-256。

## 文件说明

| 文件 | 用途 |
| --- | --- |
| `PKGBUILD` | Arch Linux 软件包构建规则 |
| `.SRCINFO` | 软件包元数据信息 |
| `install.sh` | 使用仓库当前版本构建并安装 |
| `update.sh` | 本地查询官方 API、更新打包文件并安装 |
| `scripts/update.py` | 版本检查、下载链接验证和校验值更新 |
| `.github/workflows/update.yml` | 每日自动检查与提交工作流 |

## 维护说明与注意事项

- 上游版本号变化时，将 `pkgver` 更新为新版本并重置 `pkgrel=1`；仅修改打包脚本时，应递增 `pkgrel`。
- 下载地址取自官方 API 的 `urlMap`，并验证 HTTPS 域名和文件名；不再假定下载目录固定。
- 当前打包过程仅从 Debian 数据归档中复制 `opt/` 和 `usr/`，与原始打包脚本一致。如果上游调整目录结构、增加其他必要文件或依赖 Debian 专用安装脚本，可能需要人工修改 `PKGBUILD`。
- 依赖列表沿用之前的打包配置；新版本如有动态库变化，需要重新检查。
- **自动更新打包元数据不等于软件运行测试**：目前自动化会检查下载与校验值、生成元数据，但不保证应用程序在图形环境中能够正常启动。
- 如果官方 API 或下载服务器不可用，自动更新任务将失败，不会将不完整的更新提交到仓库。
- AskLink 为商业软件，请遵守其许可证及上游再分发条款。

欢迎通过 GitHub Issues 反馈打包问题。
