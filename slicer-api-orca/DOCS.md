# Bambuddy Slicer API (OrcaSlicer)

This add-on provides a multi-arch (`amd64` and `aarch64`) headless OrcaSlicer slicing API sidecar built from `maziggy/orca-slicer-api` (`bambuddy/profile-resolver`) and official **OrcaSlicer `2.5.5`** AppImages with pre-extracted Bambu Lab (`BBL`) profiles.

## Network & Bambuddy Wiring

* **Default Port**: `3003/tcp` (exposed on the host so Bambuddy can reach it in `host_network` mode).
* **Bambuddy Configuration**:
  1. Ensure port `3003` is mapped under this add-on's **Network** tab (default `3003`).
  2. In the main **Bambuddy** add-on configuration, verify `orcaslicer_api_url` is set to `http://127.0.0.1:3003` (or your remapped port).
  3. In the Bambuddy Web UI, go to **`Settings` → `Workflow` → `Slicer & Pipelines` → `Slicer`**, toggle **Use Slicer API** on, confirm **OrcaSlicer** shows connected, and select it as your preferred slicer.

## Persistent Profile Storage

This add-on mounts Home Assistant's `/share` directory and automatically selects a channel-isolated `DATA_PATH` for custom uploaded profiles:
* **Stable channel**: `/share/bambuddy/slicer/orca`
* **Dev channel**: `/share/bambuddy-dev/slicer/orca`

Bundled Bambu Lab (`BBL`) machine, process, and filament profiles are pre-packaged inside the image; custom profile overrides uploaded through Bambuddy persist under `/share`.

## Compatibility Note

Some `.3mf` project files authored in recent Bambu Studio releases contain Bambu-specific profile metadata that OrcaSlicer cannot always slice cleanly. On `amd64` hosts, you can run both **Slicer API (OrcaSlicer)** and **Slicer API (Bambu Studio)** side by side and switch engines in Bambuddy as needed.

## Health Check & Troubleshooting

* **Health endpoint**: `GET http://<your-ha-ip>:3003/health` (checked every 30 seconds via Docker `HEALTHCHECK` and monitored by Home Assistant Supervisor).
* **Port conflict**: If another service already uses port `3003`, change the host port in this add-on's **Network** settings and update `orcaslicer_api_url` in the Bambuddy add-on configuration to match.
* **Logs**: Check this add-on's **Log** tab to verify `Using DATA_PATH=...` and server startup on port `3003`.
