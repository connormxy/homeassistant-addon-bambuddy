# Configuration

The Bambuddy Obico ML API is designed to run silently alongside Bambuddy using the official CPU-only multi-arch ONNX image (`ghcr.io/thespaghettidetective/obico-ml-api-cpu:2026.12.28`).

## Add-on Options

### Network
* **Port (default 3333)**: The port the ML API server runs on. If you change this from `3333`, update `obico_ml_url` in the main Bambuddy app configuration or inside Bambuddy's Web UI (`Settings` > `Failure Detection`) to match — Web UI changes are preserved across restarts unless you explicitly edit `obico_ml_url` in the HA App Configuration tab.

### Bounding Boxes
* **Draw Bounding Boxes** (`draw_bounding_boxes`, default `true`): Automatically draws visual red bounding boxes around detected failures on snapshots returned by `POST /detect/` before returning them to Bambuddy. Turn this off if you prefer raw camera snapshots in your notifications.

### Optional Advanced Settings
* **ML API Token** (`ml_api_token`, optional): Sets `ML_API_TOKEN` so both `GET /p/` and `POST /detect/` require an `Authorization: Bearer <token>` header. When set, enter the same token in Bambuddy under **`Settings` → `Failure Detection` → `ML API Token`**. Leave empty to disable authentication (default, backward-compatible). The `/hc/` healthcheck endpoint remains unauthenticated.
* **Detection Threshold** (`detection_threshold`, optional, `0.01`–`0.99`): Overrides the default detection confidence threshold (`0.08` upstream default) used by `GET /p/` and as the fallback for `POST /detect/`.
* **Gunicorn Workers** (`workers`, optional, `1`–`4`, default `1`): Number of Gunicorn worker processes. Each worker loads its own ONNX model into memory; `1` is recommended for most Home Assistant hosts.
* **Log Level** (`log_level`, optional, default `info`): Log verbosity (`debug`, `info`, `warning`, `error`).

## Bambuddy Integration

Once this add-on is running, Bambuddy will automatically utilize it when `obico_ml_url` is pointed to it (default `http://127.0.0.1:3333` because Bambuddy runs with `host_network: true`, or `http://<your-ha-ip>:<port>` if remapped or hosted remotely).

Bambuddy's patched polling logic uses the `POST /detect/` endpoint exposed by this sidecar to receive failure snapshots with bounding boxes pre-drawn over spaghetti or layer shifts, while upstream `GET /p/` (with `X-Deadline` and retry support) and `GET /hc/` remain fully supported.

*(Note: The main Bambuddy application automatically translates the failure detection data sourced from this API into Home Assistant MQTT Auto-Discovery sensors like `obico_monitoring`. These sensors are created and managed entirely by the Bambuddy app wrapper, not this sidecar. See the main repository README for more details.)*
