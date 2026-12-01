# AskLink for Arch Linux

Unofficial Arch Linux `PKGBUILD` for the official prebuilt **AskLink Remote** Debian package.

- Package: `asklink-bin`
- Upstream version: **4.3.9.3**
- Package release: **1**
- Architectures: `x86_64`, `aarch64`

This is a **local Arch package recipe**, not an AUR publication. The installer downloads the upstream Debian package using the URLs in `PKGBUILD` and installs the repackaged result using `pacman`.

## Install

On Arch Linux or a compatible Arch-based distribution:

```bash
sudo pacman -S --needed git
git clone https://github.com/SDCOM-0415/asklink-aur.git
cd asklink-aur
bash install.sh
```

The script installs the necessary build tools (`base-devel` and `libarchive`), then executes `makepkg --syncdeps --install --cleanbuild --force`. **Run as a normal user**, not with `sudo bash`.

Alternatively, build directly:

```bash
sudo pacman -S --needed base-devel libarchive
makepkg -si
```

## Upgrade

```bash
cd asklink-aur
git pull --ff-only
bash install.sh
```

To uninstall:

```bash
sudo pacman -Rns asklink-bin
```

## Updating the package recipe

Change `pkgver` to the new upstream version and reset `pkgrel=1`. If only the recipe changes, increment `pkgrel`. Then run:

```bash
updpkgsums
makepkg --printsrcinfo > .SRCINFO
makepkg -si
```

Review the `PKGBUILD` and the upstream package's file layout, scripts, libraries, and license before sharing a release.

## Caveats

- The upstream download URLs for version **4.3.9.3** are constructed according to the existing AskLink URL pattern; they **have not been verified as reachable** in the authoring environment.
- This package only copies the `opt/` and `usr/` directories extracted from the Debian payload, matching the prior recipe. If the new upstream Debian package adds essential files elsewhere or requires Debian maintainer scripts, the recipe may need adjustment.
- SHA-256 checksums are currently set to `SKIP` until the actual Debian files can be fetched and hashed. Replace them with verified digests before relying on this package for redistribution.
- The dependency list is inherited from the previous recipe and has not been independently validated against the new binaries.
- This project is unofficial and not affiliated with AskLink.
