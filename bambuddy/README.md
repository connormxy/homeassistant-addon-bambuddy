<p align="center">
  <img src="https://github.com/connormxy/homeassistant-addon-bambuddy/blob/main/bambuddy/logo.png?raw=true" alt="Bambuddy Logo" width="300">
</p>

# Bambuddy App

[Bambuddy](https://github.com/maziggy/bambuddy) wrapped inside a Home Assistant App (formerly Add-on).

A self-hosted print archive and management system for Bambu Lab 3D printers.

![Supports aarch64 Architecture][aarch64-shield] ![Supports amd64 Architecture][amd64-shield]

[aarch64-shield]: https://img.shields.io/badge/aarch64-yes-green.svg
[amd64-shield]: https://img.shields.io/badge/amd64-yes-green.svg

## ⚠️ Breaking Changes (Upgrading from Pre-`0.2.4.5`)
If you are upgrading from an older pre-`0.2.4.5` installation, please create a full backup before updating — especially if you sync `/share/bambuddy` externally or previously mounted external library folders:

* **External Roots**: *Only for users mounting external folders outside `/share/bambuddy`.* Upstream Bambuddy rejects its own data directories as external roots and requires an explicit allowlist. Configure `bambuddy_external_roots` (a colon-separated list of paths) in the Home Assistant app configuration before restarting.
* **Storage Overhaul**: The core SQLite database (`bambuddy.db`) and internal state live in `/addon_configs/<slug>/data/` (e.g., `/addon_configs/628c28a8_bambuddy/data/` on stable) to keep database files out of broadly shared `/share/` folders. User-facing directories (`archive`, `virtual_printer`, `backups`, `firmware`) live in `/share/bambuddy/` (or `/share/bambuddy-dev/` for the Dev channel) and are automatically symlinked. Legacy `/share/bambuddy/data/` layouts migrate automatically on startup.
* **API Access Flags**: Existing API access flags migrate into the database automatically on first start.
* **MQTT Configuration**: Manual MQTT fields were removed from the HAOS config tab to prevent configuration conflicts. MQTT credentials are auto-discovered from the Home Assistant Supervisor (Mosquitto add-on) on startup; any custom overrides are configured directly inside the Bambuddy Web UI (`Settings` > `Integrations` > `MQTT`) and persist across restarts.

## What This Home Assistant Wrapper Adds

This is a **Home Assistant wrapper** for the upstream [Bambuddy](https://github.com/maziggy/bambuddy) project (`v1.4.0`). It adds:

- **🔌 Zero-config HA integration** — Supervisor auto-injects API URL and token; Home Assistant notifications (including 2024.6+ `notify.send_message` entities) work immediately.
- **📡 Auto-discovered MQTT** — If the Mosquitto add-on is installed, broker credentials are automatically discovered from the Supervisor and synced into Bambuddy (with Web UI overrides preserved).
- **🧩 Companion Slicer API apps** — Install **Slicer API (Bambu Studio)** on port `3001` (`amd64`) and/or **Slicer API (OrcaSlicer)** on port `3003` (`amd64`/`aarch64`) from this same repository for local server-side slicing.
- **🖼️ Prebuilt multi-arch images with OpenCV** — Built on Debian Trixie with Python 3.13 (`/opt/venv`), `ffmpeg`, and preinstalled `opencv-python-headless`, distributed via GHCR for fast installs and out-of-the-box empty plate detection.
- **🤖 AI failure detection** — Pre-wired (`obico_ml_url: http://127.0.0.1:3333`) for the companion **Obico ML API** sidecar in this repository. Push notifications include annotated bounding boxes, and three Home Assistant MQTT Auto-Discovery binary sensors (`obico_active`, `obico_failed`, `obico_monitoring`) enable reliable chamber-light automations across failure pauses.
- **⚠️ Host network mode** — Required for SSDP discovery, Virtual Printer FTPS, and camera streaming. See [DOCS.md](DOCS.md) for configuration options and port conflict details (`8000`, `8883`, `3000`, `3002`, `990`, etc.).
- **🚫 No ingress** — Bambuddy is accessed directly at `http://<your-ha-ip>:8000` (or your configured `port`). The frontend's root-context paths and WebSocket connections are incompatible with Home Assistant's Ingress iframe proxy.

---

## Upstream Bambuddy Documentation (`v1.4.0`)

Rather than duplicating a stale copy of upstream's README here, refer directly to the exact pinned upstream release packaged in this add-on:

- **Upstream README (`v1.4.0`)**: [github.com/maziggy/bambuddy/blob/v1.4.0/README.md](https://github.com/maziggy/bambuddy/blob/v1.4.0/README.md)
- **Release Notes (`v1.4.0`)**: [github.com/maziggy/bambuddy/releases/tag/v1.4.0](https://github.com/maziggy/bambuddy/releases/tag/v1.4.0)
- **Official Wiki & Guides**: [wiki.bambuddy.cool](https://wiki.bambuddy.cool)
- **Upstream Repository**: [github.com/maziggy/bambuddy](https://github.com/maziggy/bambuddy)

For Home Assistant-specific options, storage paths, and troubleshooting, see [DOCS.md](DOCS.md).

---

<sub>The Home Assistant add-on wrapper code in this repository was developed with assistance from Claude (Anthropic) and Gemini (Google). All generated code was reviewed and tested by the maintainer.</sub>
