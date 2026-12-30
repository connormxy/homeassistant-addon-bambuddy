# Changelog

## [2026.12.28] - 2026-12-30

- **Upstream Bump**: Updated base image to `ghcr.io/thespaghettidetective/obico-ml-api-cpu:2026.12.28` (`amd64` and `aarch64`).
- **App Linter Compliance**: Removed obsolete `watchdog:` (using native Docker `HEALTHCHECK`) and default `boot: auto` from `config.yaml`.

## [2026.12.5] - 2026-12-21

- **Slim Multi-Arch Upstream Base (~88% Smaller Image)**: Rebased from the ~5.46 GB CUDA `ml_api_base:1.4` image onto upstream `ghcr.io/thespaghettidetective/obico-ml-api-cpu:2026.12.5` (`python:3.8-slim` + CPU ONNX Runtime + pre-verified ONNX weights), reducing image size to ~650 MB across both `amd64` and `aarch64` with zero CUDA bloat.
- **Healthcheck Fix**: Switched Docker `HEALTHCHECK` to `curl -fsS http://127.0.0.1:3333/hc/` (trailing slash `/hc/` + 60s `--start-period` for ONNX model load).
- **Cold-Start Timeout Fix**: Updated Gunicorn launch to `--timeout 120` (matching upstream `Containerfile.cpu`), preventing the 30s default worker kill/respawn loop during cold ONNX initialization on slower hosts.
- **Upstream 2026.12.5 Reliability & Auth**: Inherited upstream `ML_API_TOKEN` Bearer auth (`auth.py`), `X-Deadline` request budgeting (`deadline.py`), and exponential-backoff retries (`backoff`) on `GET /p/`, and added optional `ml_api_token`, `detection_threshold`, `workers`, and `log_level` add-on options.
- **Preserved & Fixed Bambuddy Bounding-Box Contract**: Replaced the duplicated upstream `app/` copy with a thin `addon_wsgi.py` overlay that preserves `POST /detect/` with optional `draw_bounding_boxes` annotation (fixed YOLO center-coordinate `(xc, yc, w, h)` box alignment, added `16 MiB` request-body / `8190`-byte request-line / `16M`-pixel OpenCV DoS caps, `IMREAD_COLOR` decoding, bounded `threshold` validation, fail-closed `options.json` loading, and build-time symbol assertions) while keeping upstream `GET /p/` and `GET /hc/` intact.
- **Dead Legacy Cleanup**: Removed the unused `s6-overlay/` tree, duplicated `app/` source/requirements (`ipdb`, unpinned model fetches), and obsolete `S6_*` env vars / `io.hass.base.*` labels.

## [1.4.2.6] - 2026-07-27

**Notice**: Apologies for recent broken updates during this transition; the new Docker build pipeline issues have been fully resolved, and this update delivers the stable, pre-built containers.

- **Fix**: Fixed HAOS 404 installation errors by explicitly linking the new multi-arch image names.
- **Docker Containers**: Transitioned the release pipeline to use GitHub Actions and GHCR using Home Assistant's newest guidance for Docker builds. The add-on is now distributed as a pre-built Docker image, reducing local installation time and storage requirements.
- **Modernization**: Stripped legacy s6-overlay for a leaner, direct Python execution environment.
- **Internal**: Implemented direct configuration loading from Supervisor's `options.json`.

## [1.4.2] - 2026-06-10
- **Fix**: The `lib` directory was missing from the repository because it was excluded by the root `.gitignore`. It has now been force-added, allowing the Python server to start successfully.

## [1.4-0.1.3] - 2026-06-09
- **Bugfix**: Fixed a `Permission denied` (exit code 126) error that prevented the add-on from starting by ensuring `s6-overlay` startup scripts are properly marked as executable.

## 1.4-0.1.2
- **First Stable Release**
- Added `draw_bounding_boxes` configuration toggle to allow users to disable AI bounding boxes in snapshots if desired.

## 1.4-0.1
- Initial public release of the Bambuddy Obico ML API sidecar wrapper.
- Refactored build architecture for multi-arch compatibility (amd64, aarch64) matching standard Home Assistant paradigms.
