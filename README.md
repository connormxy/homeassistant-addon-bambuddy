# Dev Branch

<p align="center">
  <img src="https://github.com/connormxy/homeassistant-addon-bambuddy/blob/main/bambuddy/logo.png?raw=true" alt="Bambuddy Logo" width="300">
</p>

# Bambuddy – Home Assistant App Repository

[Bambuddy](https://github.com/maziggy/bambuddy) wrapped inside a Home Assistant App (formerly Add-on), with companion Slicer API and AI Failure Detection sidecars.

A self-hosted print archive and management system for Bambu Lab 3D printers with local automatic slicing and AI failure monitoring, packaged for easy deployment on Home Assistant OS.

> **Upstream Bambuddy Documentation (`v1.4.1`):** For full application features, screenshots, and user guides, see the [upstream Bambuddy v1.4.1 README](https://github.com/maziggy/bambuddy/blob/v1.4.1/README.md), [v1.4.1 Release Notes](https://github.com/maziggy/bambuddy/releases/tag/v1.4.1), and [Bambuddy Wiki](https://wiki.bambuddy.cool).

![Supports aarch64 Architecture][aarch64-shield] ![Supports amd64 Architecture][amd64-shield]

[aarch64-shield]: https://img.shields.io/badge/aarch64-yes-green.svg
[amd64-shield]: https://img.shields.io/badge/amd64-yes-green.svg

**Dev Branch:** [![Open your Home Assistant instance and show the add app repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fconnormxy%2Fhomeassistant-addon-bambuddy%23dev)

## ⚠️ Breaking Changes (Legacy v0.2.4.5+ Storage & MQTT Overhaul)
If you are upgrading from a legacy pre-`0.2.4.5` installation, please read the upgrade notes in the Bambuddy app documentation first:
* [Bambuddy Core App README](./bambuddy/README.md) (Storage Overhaul, External Roots, MQTT Configuration)

## What This App Repository Provides

This repository delivers a **multi-app ecosystem** for running Bambuddy on Home Assistant OS with minimal setup:

### 🧩 Four Installable Apps
| App | Default Port | Architectures | Purpose |
|-----|--------------|---------------|---------|
| **[Bambuddy](./bambuddy/README.md)** | `8000` | `amd64`, `aarch64` | Core application — printer monitoring, archive, queue, virtual printer, MCP server, notifications |
| **[Slicer API (Bambu Studio)](./slicer-api-bambu/README.md)** | `3001` | `amd64` only | Optional headless slicing sidecar wrapping `ghcr.io/maziggy/bambu-studio-api` (Bambu Studio CLI) |
| **[Slicer API (OrcaSlicer)](./slicer-api-orca/README.md)** | `3003` | `amd64`, `aarch64` | Optional headless slicing sidecar running official OrcaSlicer CLI with bundled BBL profiles |
| **[Obico ML API](./obico-ml-api/README.md)** | `3333` | `amd64`, `aarch64` | Optional slim CPU-only ONNX sidecar for local AI failure detection |

Install the main **Bambuddy** app **and** any optional sidecars you need.
*(Also recommended is the [HA Bambu Lab Integration](https://github.com/greghesp/ha-bambulab) for native printer controls and sensors directly inside Home Assistant; Bambuddy complements it with print archiving, local slicing, and Obico failure-monitoring entities.)*

### 🔌 Zero-Config Home Assistant Integration
- **Home Assistant API**: API connectivity is automatic — the Supervisor injects the necessary tokens at startup, including support for modern HA `notify.send_message` entities. Configure notifications in Bambuddy's `Settings` > `Notifications`.
- **MQTT**: If the [Mosquitto add-on](https://github.com/home-assistant/addons/tree/master/mosquitto) is installed, broker credentials are auto-detected from the Supervisor on first startup (and can be overridden inside Bambuddy's Web UI).
- **Timezone**: Automatically injected by the Supervisor.
- **Native HA MQTT Discovery & MCP (`v1.4.0+`)**: Upstream Bambuddy includes native Home Assistant MQTT Auto-Discovery and a built-in Model Context Protocol server at `http://<your-ha-ip>:8000/mcp` (opt-in under `Settings` → `API Keys` → `MCP Server`; requires Authentication enabled and an API key).

### ⚙️ Local "One-Click" Slicing: Bambu Studio and/or OrcaSlicer
- **Automatic slicing in browser** — Install either or both headless slicer sidecars to slice `.3mf` files on demand directly inside Bambuddy without cloud dependencies.
- **Pre-wired defaults** — Bambuddy defaults to `http://127.0.0.1:3001` (Bambu Studio) and `http://127.0.0.1:3003` (OrcaSlicer) for co-located sidecars, and lets you select your preferred slicer in the add-on config or `Settings` → `Workflow` → `Slicer & Pipelines` → `Slicer` (toggle **Use Slicer API** on to route browser slicing through the sidecars).
- **Persistent custom profiles** — Uploaded custom slicer profiles are stored in channel-isolated `/share/bambuddy/slicer/{bambu,orca}` directories (or `/share/bambuddy-dev/slicer/{bambu,orca}` on the Dev channel); `slicer-api-bambu` is `amd64`-only because Bambu Studio's Linux CLI is x86_64-only, while `slicer-api-orca` supports both `amd64` and `aarch64`.
- **OrcaSlicer compatibility note** — Some `.3mf` files created by recent Bambu Studio releases may not slice cleanly in OrcaSlicer; on `amd64` hosts, installing **Slicer API (Bambu Studio)** is recommended if you primarily author projects in Bambu Studio.

### 🖼️ Prebuilt Multi-Arch Images & Empty Plate Detection (OpenCV)
- All four apps ship as **prebuilt GHCR container images**, so Home Assistant installs and updates them in seconds instead of compiling dependencies from source on your HAOS device.
- The **Bambuddy** image runs on Debian Trixie with Python 3.13 (`/opt/venv`) and includes preinstalled `opencv-python-headless` and `ffmpeg` so empty plate detection and camera timelapses work out of the box (configure empty plate detection on the Printer card in the Bambuddy web UI).

### 🍝 AI Failure Detection (Obico ML)
- **Local Spaghetti Detection** — Bambuddy can monitor your printer's camera feed in real time and detect print failures (spaghetti, layer shifts, etc.) via the included **Obico ML API** add-on. *(Originally adapted from [nobodyguy/obico_ml_ha_addon](https://github.com/nobodyguy/obico_ml_ha_addon) and now built as a thin overlay on the official slim multi-arch CPU ONNX image `ghcr.io/thespaghettidetective/obico-ml-api-cpu`, weighing ~650–700 MB vs ~5.5 GB for legacy CUDA builds.)*
- **Works in LAN / Developer Mode** — While some Bambu models have built-in LIDAR for first-layer inspection, continuous AI print monitoring is a Bambu Cloud feature unavailable in LAN-only mode. Obico ML fills that gap locally for all models.
- **Annotated Failure Snapshots** — The **Obico ML API** sidecar preserves upstream `GET /p/` and `GET /hc/` while exposing `POST /detect/`, which draws visual red bounding boxes around detected failures and passes them directly into Bambuddy's Home Assistant push notifications (configurable via `draw_bounding_boxes`).
- **Smart Failure-Monitoring MQTT Sensors** — Designed to complement the [HA Bambu Lab Integration](https://github.com/greghesp/ha-bambulab), the Bambuddy wrapper publishes three Home Assistant MQTT Auto-Discovery binary sensors per printer so you can build clean chamber-light and alert automations across failure pauses:
  - `binary_sensor.bambuddy_<serial>_obico_active`: `ON` only while actively checking frames (turns `OFF` when paused).
  - `binary_sensor.bambuddy_<serial>_obico_failed`: `ON` while a spaghetti failure is currently latched (stays `ON` during the pause, clears on resume).
  - `binary_sensor.bambuddy_<serial>_obico_monitoring`: `ON` whenever Obico is active **or** a failure is latched.
  - Use `obico_monitoring` (`state == 'on'`) to keep chamber lights on while monitoring and while investigating a failure, `obico_active` if you prefer lights off as soon as a pause occurs, and `obico_failed` to trigger failure-specific alerts or light colors while a failure is latched.

## Limitations Inherent to Bambuddy

### ⚠️ Host Network Mode Required — Check Port Assignments
Bambuddy runs in `host_network: true` mode. This is required by Bambu Lab printers and slicers for:
- SSDP printer discovery
- Virtual Printer FTPS file transfers
- Camera streaming

**Port conflict warning** — Bambuddy binds several ports on the host (`8000` fixed Web UI/API port, plus `8883`, `3000`, `3002`, `322`, `990`, `2021`, `6000`, and passive FTPS range `50000–50100`). Review [bambuddy/DOCS.md](./bambuddy/DOCS.md) for the full list and check for conflicts with other add-ons (notably Z-Wave JS UI on port `3000` and Mosquitto TLS on port `8883`).

### 🚫 Ingress Not Supported
Bambuddy is accessed directly via its web UI at `http://<your-ha-ip>:8000` — it **cannot** run behind Home Assistant's Ingress iframe proxy. The frontend uses fixed root-context paths and WebSocket connections incompatible with Ingress's dynamic `/api/hassio_ingress/<token>/` rewriting. [Bambuddy](https://github.com/maziggy/bambuddy) works cleanly over Tailscale (for example, via the [Tailscale HA Community App](https://github.com/hassio-addons/app-tailscale)) for straightforward remote access.

---

## Installation

**Dev Branch:** [![Open your Home Assistant instance and show the add app repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fconnormxy%2Fhomeassistant-addon-bambuddy%23dev)

1. Add this repository URL to your Home Assistant add-on store by clicking the button above, or manually in Home Assistant via `⚙️ Settings` > `🧩 Apps` > `🏠+ Install App` > `… Menu` > `Repositories` > `➕ Add`:
   ```text
   https://github.com/connormxy/homeassistant-addon-bambuddy#dev
   ```
2. Install the [**Bambuddy** app](https://my.home-assistant.io/redirect/supervisor_app/?app=46c1ab15_bambuddy-dev) from the [App Store](https://my.home-assistant.io/redirect/supervisor_store/).
3. *(Optional)* Install [**Slicer API (OrcaSlicer)**](https://my.home-assistant.io/redirect/supervisor_app/?app=46c1ab15_bambuddy_orca_slicer_api_dev) and/or [**Slicer API (Bambu Studio)**](https://my.home-assistant.io/redirect/supervisor_app/?app=46c1ab15_bambuddy_bambu_studio_api_dev) for automatic slicing, and [**Obico ML API**](https://my.home-assistant.io/redirect/supervisor_app/?app=46c1ab15_bambuddy_obico_ml_dev) for local AI failure detection.
4. Start the apps — Home Assistant API, MQTT, and local sidecar URLs are wired automatically.

## Configuration & Documentation

Open the **Documentation** tab inside any installed app in Home Assistant, or read the docs directly:
- [Bambuddy DOCS.md](./bambuddy/DOCS.md) — options, storage layout, Virtual Printer setup, MQTT relay, TLS trust store, and port conflict resolution
- [Slicer API (Bambu Studio) DOCS.md](./slicer-api-bambu/DOCS.md) — port `3001`, persistent profiles, and `amd64` requirement
- [Slicer API (OrcaSlicer) DOCS.md](./slicer-api-orca/DOCS.md) — port `3003`, bundled BBL profiles, and persistent profiles
- [Obico ML API DOCS.md](./obico-ml-api/DOCS.md) — port `3333`, bounding boxes, auth token, threshold, and worker tuning

---

<sub>The Home Assistant add-on wrapper code in this repository was developed with assistance from Claude (Anthropic) and Gemini (Google). All generated code was reviewed and tested by the maintainer.</sub>
