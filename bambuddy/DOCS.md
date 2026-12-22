# Bambuddy Home Assistant Add-on

## Configuration Options

This add-on provides configuration options to customize your Bambuddy installation. Most users can leave these at their default values.

### General & Debugging
* **`debug`** (default `false`): Enables verbose debug logging inside Bambuddy.
* **`port`** (optional, default `8000`): Overrides the TCP port Bambuddy listens on for its Web UI and API (`http://<your-ha-ip>:<port>`). Leave blank to use the default port `8000`. *(Note: because this add-on uses `host_network: true`, Home Assistant's **Open Web UI** link and **Watchdog** always probe `:8000`. If you set a custom `port`, disable Watchdog and open `http://<your-ha-ip>:<port>` directly.)*

### Auto-Slicing Configuration
To use automated print queuing and local headless slicing, install one or both companion Slicer API add-ons from this repository:
* **Slicer API (Bambu Studio)** (Slug: `bambuddy_bambu_studio_api`, `amd64` only, default port `3001`)
* **Slicer API (OrcaSlicer)** (Slug: `bambuddy_orca_slicer_api`, `amd64` & `aarch64`, default port `3003`)

Because Bambuddy runs in `host_network` mode, it reaches co-located sidecars over loopback without extra DNS setup:
* **`bambu_studio_api_url`**: `http://127.0.0.1:3001`
* **`orcaslicer_api_url`**: `http://127.0.0.1:3003`
* **`preferred_slicer`**: Default server-side slicer engine (`bambu_studio` or `orcaslicer`), reconciled into Bambuddy's database on startup. *(Note: Bambuddy `v1.4.0+` defaults to desktop protocol links until you enable **Use Slicer API** inside Bambuddy's Web UI under `Settings` > `Slicer`. In the File Manager 3D Model Viewer, a split-button dropdown also lets you open models in Bambu Studio or OrcaSlicer on the fly.)*

> **Web UI vs. HA App Config Precedence:** Database-backed options (`preferred_slicer`, `obico_ml_url`) use 3-way reconciliation — initial values seed on first boot, edits made inside Bambuddy's Web UI are preserved across restarts (with a startup log notice if HA App Config still holds an older value), and explicit changes saved in the HA App Config tab apply on the next restart.

### AI Failure Detection (Obico ML)
* **`obico_ml_url`** (default `http://127.0.0.1:3333`): URL of your self-hosted Obico ML API server. Pre-configured to reach the companion **Bambuddy Obico ML API** add-on (`bambuddy_obico_ml`) on the same host.
* When active, Bambuddy calls the sidecar's `POST /detect/` endpoint for annotated bounding-box failure snapshots and publishes three Home Assistant MQTT Auto-Discovery binary sensors per printer (`obico_active`, `obico_failed`, and `obico_monitoring`).

### Security & TLS
* **`mfa_encryption_key`** (optional): A 32-character secret used to encrypt stored MFA data. Leave blank to use Bambuddy's default internal key management.
* **`use_system_trust_store`** (optional, default `false`): Enables `USE_SYSTEM_TRUST_STORE=true` and configures Python/OpenSSL to trust certificates in the container's system CA bundle (`/etc/ssl/certs/ca-certificates.crt`). Useful if Bambuddy communicates with services signed by a private or corporate CA.

### Database
* **`database_url`** (optional): By default, Bambuddy stores its SQLite database at `/addon_configs/<slug>/data/bambuddy.db`. To connect to an external PostgreSQL database instead, enter an async connection string (for example, `postgresql+asyncpg://user:pass@192.168.1.50/bambuddy`). Otherwise, **leave this blank**.

### Virtual Printer Configuration
Bambuddy can emulate a physical Bambu Lab printer so Bambu Studio or OrcaSlicer can send jobs directly to it over FTPS:
* **`virtual_printer_pasv_address`** (optional): Explicit IP address advertised in Passive FTP (`PASV`) data responses (for example, `192.168.1.100`). Leave blank on standard flat local networks.
* **`virtual_printer_advertise_address`** (optional): Explicit IP address announced in SSDP discovery responses for multi-homed hosts or VLAN routing setups. Leave blank on standard flat local networks.

### External Storage & File Manager
To browse additional shared folders on your Home Assistant host (such as a mounted NAS share) inside Bambuddy's File Manager:
* **`bambuddy_external_roots`** (optional): A colon-separated allowlist of paths the File Manager may access (for example, `/share/nas_drive:/share/external_models`). Upstream Bambuddy rejects its own data directory as an external root, so do **not** include `/share/bambuddy`.

### MQTT Relay & Home Assistant Integration
Bambuddy connects directly to your printers and can relay events and Home Assistant MQTT Auto-Discovery entities to your MQTT broker:
* **Automatic setup**: If the official Mosquitto add-on is installed, broker host, port, TLS setting, and credentials are auto-discovered from the Home Assistant Supervisor on startup.
* **Custom broker overrides**: Manual MQTT fields are intentionally omitted from the HAOS add-on config tab to prevent split-brain conflicts. Configure custom brokers directly inside the **Bambuddy Web UI** (`Settings` > `Integrations` > `MQTT`); UI edits persist across restarts and take precedence over auto-discovery.
* **Home Assistant Notifications**: Both legacy Mobile App device actions (`notify.mobile_app_<device>`) and modern Home Assistant `notify.*` entities (such as `notify.my_phone` or Notify Entity groups, automatically routed via `notify.send_message`) work out of the box. *(Note: Home Assistant's `notify.send_message` entity action currently accepts only `title` and `message`; use a legacy `notify.mobile_app_<device>` action if you want rich push photo attachments such as Obico failure snapshots.)*
* **Built-in MCP Server (`v1.4.0+`)**: Bambuddy exposes its Model Context Protocol endpoint at `http://<your-ha-ip>:8000/mcp` (using your configured `port`).

### Network Ports (Host Network Mode)
Because Virtual Printer emulation, SSDP discovery, and camera streaming require direct LAN visibility, this add-on runs with `host_network: true`. Check for conflicts with other add-ons:
* **`8000` (TCP)**: Bambuddy Web UI and API (overridable via `port`).
* **`8883` (TCP)**: Virtual Printer MQTT status stream *(conflicts with Mosquitto TLS if enabled on `8883`; move Mosquitto's TLS port if needed)*.
* **`3000` & `3002` (TCP)**: Virtual Printer handshake / slicer proxy *(conflicts with Z-Wave JS UI default port `3000`; remap Z-Wave JS UI's host port if installed)*.
* **`322` & `6000` (TCP)**: RTSP camera streaming ports.
* **`990` (TCP) & `50000–50100` (TCP)**: FTPS control and passive file-transfer ports.
* **`2021` (UDP)**: Virtual Printer SSDP discovery broadcast.

### Persistent Data & Storage Layout
Bambuddy separates sensitive database state from user-facing print files using Home Assistant's `/addon_configs` and `/share` mounts:

* **`/addon_configs/<slug>/data/bambuddy.db`**: Persistent SQLite database (print history, settings, presets, and statistics). On the stable channel `<slug>` is `628c28a8_bambuddy` (and `46c1ab15_bambuddy-dev` on the Dev channel).
* **`/addon_configs/<slug>/logs/`**: Application diagnostic logs.
* **`/share/bambuddy/archive/`**: Print archives, `.3mf` files, thumbnails, and timelapses.
* **`/share/bambuddy/virtual_printer/`**: Files received via the Virtual Printer.
* **`/share/bambuddy/backups/`**: Automated `.zip` database backups.
* **`/share/bambuddy/firmware/`**: Downloaded printer firmware cache.

*(Channel isolation: The Dev channel stores its share folders under `/share/bambuddy-dev/` so testing Dev releases never overwrites your production `/share/bambuddy/` files.)*

**Importing Custom Presets:**
You do not need to drop preset files into `/share` manually. Upload custom `.json` or `.3mf` presets through the **Bambuddy Web UI** (`Presets` / `Library`); they are stored permanently in your `/addon_configs/<slug>/data/` database and linked archive storage.

---

## Support & Upstream Docs
- **App Logs**: Check the **Log** tab on the Bambuddy app page in Home Assistant, or inspect `/addon_configs/<slug>/logs/` via Samba or SSH.
- **Upstream Bambuddy Docs (`v1.4.0`)**: [README](https://github.com/maziggy/bambuddy/blob/v1.4.0/README.md) · [Release Notes](https://github.com/maziggy/bambuddy/releases/tag/v1.4.0) · [Wiki](https://wiki.bambuddy.cool)
