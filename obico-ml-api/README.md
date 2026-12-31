# Bambuddy Obico ML API

A self-hosted, headless Obico ML API sidecar for [Bambuddy](https://github.com/connormxy/homeassistant-addon-bambuddy). This add-on provides local CPU-only AI print failure detection (spaghetti, layer shifts) without relying on cloud services or CUDA GPUs.

Built as a thin overlay on top of the official slim multi-arch `ghcr.io/thespaghettidetective/obico-ml-api-cpu:2026.12.28` image (`amd64` and `aarch64`), it keeps upstream `GET /p/` and `GET /hc/` intact while adding the `POST /detect/` endpoint that natively returns images with bounding boxes drawn over detected failures for rich Bambuddy notifications.

## Credits & Acknowledgements
This add-on was originally adapted from **[nobodyguy's obico_ml_ha_addon](https://github.com/nobodyguy/obico_ml_ha_addon)**. Huge thanks to them for pioneering the integration of the Obico ML API into the Home Assistant ecosystem.

The core AI engine and slim CPU ONNX container are powered by the open-source **[Obico Server](https://github.com/TheSpaghettiDetective/obico-server)** project (formerly The Spaghetti Detective).

## Features
- Slim CPU-only ONNX Runtime image (~693 MB uncompressed vs ~5.46 GB legacy CUDA image) with pre-verified model weights for both `amd64` and `aarch64`.
- Preserved upstream `GET /p/` (including `ML_API_TOKEN` Bearer auth, `X-Deadline`, and retry logic) and `GET /hc/` healthcheck.
- Enhanced `POST /detect/` endpoint returning pre-annotated bounding box snapshots (can be toggled off via `draw_bounding_boxes`).
- Seamless integration with the Bambuddy add-on.

## Installation
This add-on is part of the Bambuddy Home Assistant add-on repository. Install it alongside the main Bambuddy add-on to enable local AI detection.

## Configuration
See [DOCS.md](DOCS.md) for configuration options.
