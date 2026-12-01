# Maintainer: SDCOM-0415
# Repackages the official AskLink Debian binary package for Arch Linux.

pkgname=asklink-bin
pkgver=4.3.9.3
pkgrel=1
pkgdesc='AskLink Remote'
arch=('x86_64' 'aarch64')
url='https://www.asklink.com'
license=('commercial')
depends=(
    'pulse-native-provider'
    'libxtst'
    'libdrm'
    'alsa-lib'
    'jack'
)

source_x86_64=("https://dl.asklink.com/linux/${pkgver}/AskLink-${pkgver}-x86_64.deb")
source_aarch64=("https://dl.asklink.com/linux/${pkgver}/AskLink-${pkgver}-aarch64.deb")
sha256sums_x86_64=('SKIP')
sha256sums_aarch64=('SKIP')
noextract=("AskLink-${pkgver}-x86_64.deb" "AskLink-${pkgver}-aarch64.deb")

prepare() {
    local deb="${srcdir}/AskLink-${pkgver}-${CARCH}.deb"
    local unpack_dir="${srcdir}/deb-archive"
    local payload_dir="${srcdir}/payload"
    local data_archive

    install -d "${unpack_dir}" "${payload_dir}"
    bsdtar -xf "${deb}" -C "${unpack_dir}"

    data_archive=$(find "${unpack_dir}" -maxdepth 1 -type f -name 'data.tar.*' -print -quit)
    if [[ -z "${data_archive}" ]]; then
        printf 'ERROR: no data.tar.* found in %s\n' "${deb}" >&2
        return 1
    fi

    bsdtar -xf "${data_archive}" -C "${payload_dir}"
}

package() {
    local dirname

    for dirname in opt usr; do
        if [[ -d "${srcdir}/payload/${dirname}" ]]; then
            cp -a "${srcdir}/payload/${dirname}" "${pkgdir}/"
        fi
    done
}
