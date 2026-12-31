# Bambuddy Slicer API (Bambu Studio)

This add-on provides a headless Bambu Studio slicing API sidecar wrapping `ghcr.io/maziggy/bambu-studio-api:bambuddy-1.4.0` (Bambu Studio `02.09.02.65`).

## Architecture Requirement

* **`amd64` (x86_64) only**: Upstream Bambu Studio only publishes Linux x86_64 binaries. On `aarch64` (ARM64) hosts such as Raspberry Pi or Home Assistant Yellow/Green, install **Bambuddy Slicer API (OrcaSlicer)** instead.

## Network & Bambuddy Wiring

* **Default Port**: `3001/tcp` (exposed on the host so Bambuddy can reach it in `host_network` mode).
* **Bambuddy Configuration**:
  1. Ensure port `3001` is mapped under this add-on's **Network** tab (default `3001`).
  2. In the main **Bambuddy** add-on configuration, verify `bambu_studio_api_url` is set to `http://127.0.0.1:3001` (or your remapped port).
  3. In the Bambuddy Web UI, go to **`Settings` → `Workflow` → `Slicer & Pipelines` → `Slicer`**, toggle **Use Slicer API** on, confirm **Bambu Studio** shows connected, and select it as your preferred slicer.

## Persistent Profile Storage

This add-on mounts Home Assistant's `/share` directory and automatically selects a channel-isolated `DATA_PATH` for custom uploaded profiles:
* **Stable channel**: `/share/bambuddy/slicer/bambu`
* **Dev channel**: `/share/bambuddy-dev/slicer/bambu`

Built-in Bambu Studio profiles are bundled inside the container image; only user-uploaded profile overrides are written to `/share`.

## Health Check & Troubleshooting

* **Health endpoint**: `GET http://<your-ha-ip>:3001/health` (checked every 30 seconds via Docker `HEALTHCHECK` and monitored by Home Assistant Supervisor).
* **Port conflict**: If another service already uses port `3001`, change the host port in this add-on's **Network** settings and update `bambu_studio_api_url` in the Bambuddy add-on configuration to match.
* **Logs**: Check this add-on's **Log** tab to verify `Using DATA_PATH=...` and server startup on port `3001`.
