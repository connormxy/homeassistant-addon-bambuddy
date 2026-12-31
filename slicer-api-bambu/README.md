# Bambuddy Slicer API (Bambu Studio)

A headless Bambu Studio API sidecar container for local, cloud-independent slicing in [Bambuddy](https://github.com/connormxy/homeassistant-addon-bambuddy).

![Supports amd64 Architecture][amd64-shield] ![Does not support aarch64 Architecture][aarch64-shield]

[amd64-shield]: https://img.shields.io/badge/amd64-yes-green.svg
[aarch64-shield]: https://img.shields.io/badge/aarch64-no-red.svg

This Home Assistant add-on wraps the official `ghcr.io/maziggy/bambu-studio-api:bambuddy-1.4.0` image (bundling Bambu Studio `02.09.02.65` CLI) so it runs cleanly alongside the main Bambuddy add-on on `amd64` Home Assistant hosts.

## Quick Setup

1. Install and start this add-on (port `3001` is mapped by default).
2. In the main **Bambuddy** add-on config, `bambu_studio_api_url` already defaults to `http://127.0.0.1:3001`.
3. In the Bambuddy Web UI, open **`Settings` → `Workflow` → `Slicer & Pipelines` → `Slicer`**, toggle **Use Slicer API** on, and select **Bambu Studio** as your active slicer.

## Persistent Data

User-uploaded custom slicing profiles are stored in `/share/bambuddy/slicer/bambu` (or `/share/bambuddy-dev/slicer/bambu` when running the Dev channel) so they persist across container restarts and updates without colliding between release channels.

## Documentation

See [DOCS.md](DOCS.md) for port configuration, health checks, and troubleshooting.
