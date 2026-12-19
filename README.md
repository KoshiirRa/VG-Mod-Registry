# Vanguard Galaxy Mod Registry

[`catalog.v1.json`](catalog.v1.json) is the source of truth for packages offered by the Mod Manager. The initial catalog lists versioned plugin DLLs from [VG-Modpack GitHub Releases](https://github.com/KoshiirRa/VG-Modpack/releases). This repository stores catalog metadata and its validator.

The [raw catalog](https://raw.githubusercontent.com/KoshiirRa/VG-Mod-Registry/main/catalog.v1.json) is available as JSON.

## Catalog v1

- **Package ID** is stable across release tags and DLL versions. Use it for dependencies, updates, and local ownership records.
- **Release version** is the VG-Modpack distribution version on the GitHub tag. Compare these versions numerically for updates, since a DLL can be rebuilt without changing its BepInEx plugin version.
- **Compatibility** records the BepInEx major and explicitly verified Vanguard Galaxy versions. An empty game-version list means compatibility is unverified. An installer must surface that before installation and may use it to suppress automatic update offers.
- **Requirements** list hard dependency package IDs for that release. For example, EchoEnhanced requires EchoMonitor.
- **Asset** records the exact release URL, filename, size, and SHA-256 of the downloaded bytes. Catalog v1 describes individual plugin DLLs.

Publish the GitHub Release assets before adding a catalog entry. Add a new version when bytes change, and keep the existing version's checksum and URL stable. Unpublished builds, the Discord bot executable, and the manager's own plugin/preloader bundle have a separate distribution path.

Validate the catalog before committing. To also verify the published bytes, download the listed DLLs from GitHub Releases and supply their directory:

```sh
python3 verify_catalog.py
python3 verify_catalog.py --assets-dir /path/to/downloaded/release-assets
```

The optional asset directory uses `<version>/<filename>` for packages with multiple versions or the bare filename when it is unique in the catalog.

## Community publishing

The current validator accepts release assets from VG-Modpack. Community submissions need publisher-scoped package IDs and validation against each publisher's release repository.
