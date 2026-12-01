# AskLink for Arch Linux

本项目为 **AskLink Remote** 提供适用于 Arch Linux 及其衍生发行版的非官方二进制打包脚本（`PKGBUILD`）。它使用上游官方发布的 Debian 安装包（`.deb`），重新打包为可由 `pacman` 管理的 Arch Linux 软件包。

> **说明：** 本仓库托管于 GitHub，用于本地构建和安装，**目前并未发布至 AUR**，也不隶属于 AskLink 官方。

## 项目信息

| 项目 | 内容 |
| --- | --- |
| 软件包名称 | `asklink-aur` |
| 当前仓库初始版本 | `4.3.9.3-3`（后续由自动更新程序维护，以 `PKGBUILD` 为准） |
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

本地更新**只使用 GitHub 仓库中已经提交的打包配置**。AskLink 官方版本 API 由 GitHub Actions 每天检查，本机无需再次查询 API、计算 SHA-256 或修改 `PKGBUILD`。

在最初通过 `git clone` 下载的仓库目录中，以普通用户执行：

```bash
cd asklink-aur
bash update.sh
```

`update.sh` 会：

1. 执行 `git pull --ff-only`，获取 GitHub 上最新的 `PKGBUILD` 和其他文件。
2. 安装必要的本地构建工具。
3. 使用仓库已提交的版本号、下载链接及校验值，通过 `makepkg` 构建并安装 AskLink。

无需手动运行 `git pull`，也无需在本地运行 `scripts/update.py`。如 Git 拉取失败（例如网络不可用、分支无法快进或本地改动冲突），脚本会停止，不会继续构建安装。

> 注意：本地更新的版本取决于 GitHub 仓库最后一次成功提交的打包配置。即使上游刚发布新版本，在 GitHub Actions 尚未更新仓库之前，本机也不会提前获取该版本。重复运行脚本可能重新构建并安装同一版本。

首次从旧包 `asklink-bin` 迁移时，`asklink-aur` 已声明与旧包冲突并提供旧包名；若 pacman 提示替换冲突包，请确认后继续。若无法自动处理，可先卸载旧包，再安装新包。

### 卸载

```bash
sudo pacman -Rns asklink-aur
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
| `update.sh` | 拉取 GitHub 最新打包配置，并构建安装 |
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
