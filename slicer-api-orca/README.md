# Bambuddy Slicer API (OrcaSlicer)

A headless OrcaSlicer API sidecar container for local, cloud-independent slicing in [Bambuddy](https://github.com/connormxy/homeassistant-addon-bambuddy).

![Supports aarch64 Architecture][aarch64-shield] ![Supports amd64 Architecture][amd64-shield]

[aarch64-shield]: https://img.shields.io/badge/aarch64-yes-green.svg
[amd64-shield]: https://img.shields.io/badge/amd64-yes-green.svg

This multi-arch Home Assistant add-on builds `maziggy/orca-slicer-api` (`bambuddy/profile-resolver`) together with the official **OrcaSlicer `2.5.5`** AppImages and bundled Bambu Lab (`BBL`) profiles for both `amd64` and `aarch64` hosts.

## Quick Setup

1. Install and start this add-on (port `3003` is mapped by default).
2. In the main **Bambuddy** add-on config, `orcaslicer_api_url` already defaults to `http://127.0.0.1:3003`.
3. In the Bambuddy Web UI, open **`Settings` → `Workflow` → `Slicer & Pipelines` → `Slicer`**, toggle **Use Slicer API** on, and select **OrcaSlicer** as your active slicer.

## Persistent Data

User-uploaded custom slicing profiles are stored in `/share/bambuddy/slicer/orca` (or `/share/bambuddy-dev/slicer/orca` when running the Dev channel) so they persist across container restarts and updates without colliding between release channels.

## Documentation

See [DOCS.md](DOCS.md) for port configuration, bundled profiles, health checks, and troubleshooting.
