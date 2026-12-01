# AskLink for Arch Linux

Unofficial Arch Linux binary repackaging recipe for **AskLink Remote**.

- Package: `asklink-bin`
- Current recipe: **4.3.9.3-1** (automatically updated when upstream changes)
- Architectures: `x86_64`, `aarch64`
- Official version API: https://api.asklink.com/download/info?osType=LINUX

The project is hosted on GitHub for local package builds. It is **not** an AUR publication.

## Install

On Arch Linux or a compatible distribution, run as a normal user:

```bash
sudo pacman -S --needed git
git clone https://github.com/SDCOM-0415/asklink-aur.git
cd asklink-aur
bash install.sh
```

The script installs build prerequisites and calls `makepkg --syncdeps --install --cleanbuild --force`. Do not run the script with `sudo`.

## Update locally

**Option A: use the repository's latest committed recipe**

```bash
cd asklink-aur
git pull --ff-only
bash install.sh
```

**Option B: query the official API immediately and install**

```bash
cd asklink-aur
bash update-local.sh
```

Option B runs `scripts/update.py`, which reads `data.version`, `data.urlMap["x86-deb"]`, and `data.urlMap["ARM-deb"]`, verifies the HTTPS download hosts and filenames, hashes both Debian archives with SHA-256 when needed, updates `PKGBUILD`, regenerates `.SRCINFO`, and builds/installs using `makepkg`. Local recipe edits are not automatically pushed to GitHub.

Uninstall:

```bash
sudo pacman -Rns asklink-bin
```

## Automatic GitHub updates

The workflow [`.github/workflows/update.yml`](.github/workflows/update.yml) runs **daily at 03:17 UTC (11:17 Singapore/Beijing time)** and can also be started manually in **Actions → Check AskLink updates → Run workflow**.

It:
1. Fetches the official Linux release API.
2. Checks `data.version` and architecture-specific Debian URLs in `data.urlMap`.
3. Refuses a downgrade, and only downloads the two upstream `.deb` files when their URL/version changes or checksums have not been populated.
4. Writes SHA-256 checksums to `PKGBUILD` and generates `.SRCINFO` using Arch Linux's `makepkg` in a container.
5. Commits `PKGBUILD` and `.SRCINFO` automatically to the checked-out branch if they changed.

GitHub Actions requires **Settings → Actions → General → Workflow permissions → Read and write permissions** (or another configuration that grants the workflow `contents: write`). Organization policy and branch protection may additionally restrict pushes. Scheduled workflows run on the default branch and can be delayed by GitHub.

The first workflow run is expected to migrate the initial hand-authored download URLs to the real URLs from the API, even if the version remains 4.3.9.3. It also replaces `SKIP` checksums, provided both upstream downloads are reachable.

## Maintainer notes

- A version change resets `pkgrel` to `1`; packaging-only changes should increment `pkgrel`.
- The updater intentionally derives sources from the **actual API URL map**, not from a guessed directory layout.
- Only `opt/` and `usr/` from the Debian data payload are repackaged, matching the prior recipe. If upstream adds required files elsewhere or relies on Debian maintainer scripts, review the package recipe.
- Dependency names are carried over from the earlier recipe and should be reviewed against new binaries.
- Auto-updating the recipe is **not** the same as testing the installed app. CI currently checks metadata generation and download hashes, not GUI execution.
- AskLink is commercial software; respect its license and upstream redistribution terms.
