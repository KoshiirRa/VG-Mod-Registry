#!/usr/bin/env python3
"""Validate the curated registry and optionally verify its downloaded assets."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

CATALOG = Path(__file__).with_name("catalog.v1.json")
RELEASES = "https://github.com/KoshiirRa/VG-Modpack/releases/download"
PACKAGE_ID = re.compile(r"[a-z][a-z0-9-]*")
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
DLL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.dll")
SHA256 = re.compile(r"[0-9a-f]{64}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


def validate(catalog):
    require(type(catalog["schemaVersion"]) is int and catalog["schemaVersion"] == 1,
            "Unsupported catalog schema")
    packages = catalog["packages"]
    require(isinstance(packages, list) and packages, "Expected a nonempty packages list")
    package_ids = set()
    assets = []
    dependencies = []
    urls = set()

    for package in packages:
        package_id = package["id"]
        require(isinstance(package_id, str) and PACKAGE_ID.fullmatch(package_id),
                f"Invalid package ID: {package_id}")
        require(package_id not in package_ids, f"Duplicate package ID: {package_id}")
        package_ids.add(package_id)
        require(is_text(package["name"]), f"{package_id}: missing display name")
        releases = package["releases"]
        require(isinstance(releases, list) and releases, f"{package_id}: missing releases")
        versions = set()

        for release in releases:
            version = release["version"]
            label = f"{package_id} {version}"
            require(isinstance(version, str) and VERSION.fullmatch(version),
                    f"{label}: invalid stable version")
            require(version not in versions, f"{label}: duplicate release")
            versions.add(version)
            require(type(release["bepInExMajor"]) is int and release["bepInExMajor"] == 5,
                    f"{label}: expected BepInEx 5")
            games = release["verifiedGameVersions"]
            require(isinstance(games, list) and all(is_text(game) for game in games)
                    and len(set(games)) == len(games), f"{label}: invalid game versions")
            required = release["requires"]
            require(isinstance(required, list) and all(is_text(dep) for dep in required)
                    and len(set(required)) == len(required), f"{label}: invalid requirements")
            dependencies.append((package_id, version, required))

            asset = release["asset"]
            name = asset["name"]
            require(isinstance(name, str) and DLL_NAME.fullmatch(name), f"{label}: invalid DLL name")
            url = asset["url"]
            require(url == f"{RELEASES}/v{version}/{name}", f"{label}: unexpected asset URL")
            require(url not in urls, f"{label}: duplicate asset URL")
            urls.add(url)
            require(type(asset["sizeBytes"]) is int and asset["sizeBytes"] > 0,
                    f"{label}: invalid asset byte count")
            digest = asset["sha256"]
            require(isinstance(digest, str) and SHA256.fullmatch(digest), f"{label}: invalid SHA-256")
            assets.append((version, asset))

    for package_id, version, required in dependencies:
        for dependency in required:
            require(dependency != package_id and dependency in package_ids,
                    f"{package_id} {version}: invalid dependency {dependency}")
    return assets


def verify_bytes(assets, root):
    uses = Counter(asset["name"] for _, asset in assets)
    for version, asset in assets:
        name = asset["name"]
        path = root / version / name
        if not path.is_file() and uses[name] == 1:
            path = root / name
        require(path.stat().st_size == asset["sizeBytes"], f"{path}: incorrect size")
        with path.open("rb") as stream:
            digest = hashlib.sha256()
            for block in iter(lambda: stream.read(65536), b""):
                digest.update(block)
        require(digest.hexdigest() == asset["sha256"], f"{path}: incorrect SHA-256")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=CATALOG)
    parser.add_argument("--assets-dir", type=Path)
    args = parser.parse_args()

    try:
        assets = validate(json.loads(args.catalog.read_text(encoding="utf-8")))
        if args.assets_dir:
            verify_bytes(assets, args.assets_dir)
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(1, f"Registry validation failed: {error}\n")

    result = " and verified their bytes" if args.assets_dir else ""
    print(f"Validated {len(assets)} catalog assets{result}.")


if __name__ == "__main__":
    main()
