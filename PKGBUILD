# Maintainer: SDCOM-0415
# 将 AskLink 官方 Debian 二进制包重新打包为 Arch Linux 软件包。

pkgname=asklink-aur
pkgver=4.3.9.3
pkgrel=3
pkgdesc='AskLink Remote'
arch=('x86_64' 'aarch64')
url='https://www.asklink.com'
license=('commercial')
provides=('asklink-bin')
conflicts=('asklink-bin')
replaces=('asklink-bin')
depends=(
    'pulse-native-provider'
    'libxtst'
    'libdrm'
    'alsa-lib'
    'jack'
)

source_x86_64=("https://dl.asklink.com/download/linux/AskLink-4.3.9.3-x86_64.deb")
source_aarch64=("https://dl.asklink.com/download/linux/AskLink-4.3.9.3-aarch64.deb")
sha256sums_x86_64=('24911af6aa891cbba706059da3d020b8335b52ee3422413d2e8072aabba6233e')
sha256sums_aarch64=('0a5071b42fb4b18f535802246868c1125556cadf7858348a7e9a9104ada349b3')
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
        printf '错误：在 %s 中未找到 data.tar.*\n' "${deb}" >&2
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
