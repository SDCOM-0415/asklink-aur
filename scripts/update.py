#!/usr/bin/env python3
"""Synchronize PKGBUILD sources, version and SHA-256 checksums with AskLink's API."""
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
AGENT = "asklink-aur-updater/1.0"
TIMEOUT = 45


def fetch_json():
    req = urllib.request.Request(API, headers={"User-Agent": AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
        return json.load(response)


def parse_version(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", value):
        raise ValueError("Unexpected upstream version format: {!r}".format(value))
    return tuple(int(part) for part in value.split("."))


def replace_assignment(text, name, value):
    pattern = r"(?m)^" + re.escape(name) + r"=.*$"
    updated, count = re.subn(pattern, lambda _: name + "=" + value, text)
    if count != 1:
        raise ValueError("Expected one assignment for " + name)
    return updated


def validated_url(value, version, suffix):
    if not isinstance(value, str):
        raise ValueError("Missing upstream URL for " + suffix)
    parsed = urlparse(value)
    expected_file = "AskLink-{}-{}.deb".format(version, suffix)
    if (parsed.scheme != "https" or parsed.hostname != "dl.asklink.com"
            or parsed.username or parsed.password or parsed.port
            or parsed.query or parsed.fragment
            or Path(parsed.path).name != expected_file):
        raise ValueError("Unexpected download URL: " + value)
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
        raise ValueError("Empty download: " + url)
    return digest.hexdigest()


def main():
    payload = fetch_json()
    if payload.get("errcode") != 0 or not isinstance(payload.get("data"), dict):
        raise ValueError("AskLink API returned an error or invalid data")
    data = payload["data"]
    version = data["version"]
    new_version = parse_version(version)
    urls = data.get("urlMap")
    if not isinstance(urls, dict):
        raise ValueError("AskLink API has no urlMap")
    x86_url = validated_url(urls.get("x86-deb"), version, "x86_64")
    arm_url = validated_url(urls.get("ARM-deb"), version, "aarch64")

    original = PKGBUILD.read_text(encoding="utf-8")
    match = re.search(r"(?m)^pkgver=([0-9.]+)$", original)
    if not match:
        raise ValueError("Cannot read pkgver from PKGBUILD")
    old_version = match.group(1)
    if new_version < parse_version(old_version):
        print("API version {} is older than packaged {}; no downgrade.".format(version, old_version))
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

    # Only redownload when version/source changes or checksums are not yet populated.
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
            print("Hashing " + url, flush=True)
            checksum = sha256_download(url)
        desired = replace_assignment(desired, sha_name, "('" + checksum + "')")

    if desired == original:
        print("Already up to date: " + version)
        return 0
    PKGBUILD.write_text(desired, encoding="utf-8")
    print("Updated PKGBUILD: {} -> {}".format(old_version, version))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, ValueError, OSError, json.JSONDecodeError) as exc:
        print("Update failed: " + str(exc), file=sys.stderr)
        sys.exit(1)
