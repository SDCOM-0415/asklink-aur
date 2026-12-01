#!/usr/bin/env python3
"""通过 AskLink 官方 API 同步 PKGBUILD 的版本、下载地址和 SHA-256 校验值。"""
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

API = "https://api.asklink.com/download/info?osType=LINUX"
ROOT = Path(__file__).resolve().parents[1]
PKGBUILD = ROOT / "PKGBUILD"
README = ROOT / "README.md"
AGENT = "asklink-aur-updater/1.0"
TIMEOUT = 45


def fetch_json():
    req = urllib.request.Request(API, headers={"User-Agent": AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
        return json.load(response)


def parse_version(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", value):
        raise ValueError("上游版本号格式不符合预期：{!r}".format(value))
    return tuple(int(part) for part in value.split("."))


def replace_assignment(text, name, value):
    pattern = r"(?m)^" + re.escape(name) + r"=.*$"
    updated, count = re.subn(pattern, lambda _: name + "=" + value, text)
    if count != 1:
        raise ValueError("预期仅有一处变量赋值：" + name)
    return updated


def validated_url(value, version, suffix):
    if not isinstance(value, str):
        raise ValueError("缺少对应架构的上游下载地址：" + suffix)
    parsed = urlparse(value)
    expected_file = "AskLink-{}-{}.deb".format(version, suffix)
    if (parsed.scheme != "https" or parsed.hostname != "dl.asklink.com"
            or parsed.username or parsed.password or parsed.port
            or parsed.query or parsed.fragment
            or Path(parsed.path).name != expected_file):
        raise ValueError("下载地址不符合预期：" + value)
    return value


def sha256_download(url):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    digest = hashlib.sha256()
    count = 0
    with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            count += len(chunk)
            digest.update(chunk)
    if count == 0:
        raise ValueError("下载文件为空：" + url)
    return digest.hexdigest()


def main():
    payload = fetch_json()
    if payload.get("errcode") != 0 or not isinstance(payload.get("data"), dict):
        raise ValueError("AskLink API 返回错误或数据格式无效")
    data = payload["data"]
    version = data["version"]
    new_version = parse_version(version)
    urls = data.get("urlMap")
    if not isinstance(urls, dict):
        raise ValueError("AskLink API 返回数据缺少 urlMap")
    x86_url = validated_url(urls.get("x86-deb"), version, "x86_64")
    arm_url = validated_url(urls.get("ARM-deb"), version, "aarch64")

    original = PKGBUILD.read_text(encoding="utf-8")
    match = re.search(r"(?m)^pkgver=([0-9.]+)$", original)
    if not match:
        raise ValueError("无法从 PKGBUILD 读取 pkgver")
    old_version = match.group(1)
    if new_version < parse_version(old_version):
        print("API 版本 {} 低于当前打包版本 {}，跳过降级。".format(version, old_version))
        return 0

    url_lines = {
        "source_x86_64": '("' + x86_url + '")',
        "source_aarch64": '("' + arm_url + '")',
    }
    desired = original
    desired = replace_assignment(desired, "pkgver", version)
    if version != old_version:
        desired = replace_assignment(desired, "pkgrel", "1")
    for name, value in url_lines.items():
        desired = replace_assignment(desired, name, value)

    # 仅在版本、下载地址发生变化或尚未填写校验值时重新下载。
    def existing(name):
        found = re.search(r"(?m)^" + re.escape(name) + r"=\('([^']+)'\)$", original)
        return found.group(1) if found else None

    for source_name, sha_name, url in (
        ("source_x86_64", "sha256sums_x86_64", x86_url),
        ("source_aarch64", "sha256sums_aarch64", arm_url),
    ):
        new_source = url_lines[source_name]
        old_source = re.search(r"(?m)^" + source_name + r"=(.*)$", original)
        checksum = existing(sha_name)
        if not old_source or old_source.group(1) != new_source or not checksum or checksum == "SKIP":
            print("正在计算 SHA-256：" + url, flush=True)
            checksum = sha256_download(url)
        desired = replace_assignment(desired, sha_name, "('" + checksum + "')")

    # README 中的版本由同一次官方 API 更新维护，避免手工硬编码。
    rel_match = re.search(r"(?m)^pkgrel=([0-9]+)$", desired)
    if not rel_match:
        raise ValueError("无法从 PKGBUILD 读取 pkgrel")
    package_version = "{}-{}".format(version, rel_match.group(1))
    readme = README.read_text(encoding="utf-8")
    pattern = r"(?m)^(\\| 当前软件包版本 \\| )[^\\n]*( \\|)$"
    updated_readme, count = re.subn(
        pattern,
        lambda m: m.group(1) + "`" + package_version + "`（由 GitHub Actions 自动更新）" + m.group(2),
        readme,
    )
    if count != 1:
        raise ValueError("README 中未找到唯一的当前软件包版本字段")

    if desired == original and updated_readme == readme:
        print("当前已是最新版本：" + package_version)
        return 0
    if desired != original:
        PKGBUILD.write_text(desired, encoding="utf-8")
        print("已更新 PKGBUILD：{} -> {}".format(old_version, version))
    if updated_readme != readme:
        README.write_text(updated_readme, encoding="utf-8")
        print("已同步 README 当前版本：" + package_version)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, ValueError, OSError, json.JSONDecodeError) as exc:
        print("更新失败：" + str(exc), file=sys.stderr)
        sys.exit(1)
