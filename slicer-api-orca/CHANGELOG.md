# Changelog

## [2.5.5] - 2026-12-30

- **Upstream Bump**: Upgraded OrcaSlicer to `2.5.5` (official Ubuntu 24.04 `amd64` and `aarch64` AppImages).
- **Supervisor UDS Compliance**: Prefer `SUPERVISOR_SOCKET` (`/run/supervisor/api/supervisor.sock`) for `/addons/self/info` slug lookup with TCP fallback and fail-closed `exit 1`.
- **App Linter Compliance**: Removed obsolete `watchdog:` (using native Docker `HEALTHCHECK`) and default `boot: auto` from `config.yaml`.

## [2.5.4] - 2026-12-21

- **Upstream Bump**: Upgraded OrcaSlicer to `2.5.4` (official `OrcaSlicer/OrcaSlicer` AppImages for both `amd64` and `aarch64`) and pinned `maziggy/orca-slicer-api` to `a635713` for deterministic, cache-busted builds.
- **Bundled Profile Support**: Integrated upstream `fetch-bundled-profiles.sh` and `BUNDLED_PROFILES_PATH=/app/bundled-profiles/BBL` so the profile resolver works with OrcaSlicer `2.5.0+` binary preset caches (`.opc`).
- **Runtime & Permissions Fixes**: Set explicit `SLICER_FLAVOR=orca` (preventing BambuStudio CLI quirks from applying to OrcaSlicer), added `chmod -R a+rX squashfs-root`, pruned devDependencies, and auto-created `$DATA_PATH` at startup to prevent `HTTP 503` / `ENOENT`.
- **3-Tier Storage Isolation**: Auto-detect local/dev/prod add-on channel at startup (via Supervisor `/addons/self/info` slug with `HOSTNAME` fallback) to isolate `DATA_PATH` across `/share/bambuddy-local/slicer/orca`, `/share/bambuddy-dev/slicer/orca`, and `/share/bambuddy/slicer/orca`, while honoring explicit `DATA_PATH` overrides.

## [2.4.2.7] - 2026-07-28

- **Fix**: Migrated base image from Debian Bookworm to Ubuntu 24.04. This is required because upstream OrcaSlicer v2.4.2 AppImages are now compiled strictly on Ubuntu 24.04, demanding `glibc 2.39`. This resolves the immediate `GLIBC_2.38` and `GLIBCXX_3.4.32 not found` crashes.

## [2.4.2.6] - 2026-07-27

**Notice**: Apologies for recent broken updates during this transition; the new Docker build pipeline issues have been fully resolved, and this update delivers the stable, pre-built containers.

- **Fix**: Fixed HAOS 404 installation errors by explicitly linking the new multi-arch image names.
- **Docker Containers**: Transitioned the release pipeline to use GitHub Actions and GHCR using Home Assistant's newest guidance for Docker builds. The add-on is now distributed as a pre-built Docker image, reducing local installation time and storage requirements.
- **Source Build**: Transitioned the build pipeline to compile natively from the upstream source repository, ensuring better long-term reliability and flexibility.
- **Base Image**: Rebased the Docker image from Alpine to Debian Bookworm (`node:22-bookworm-slim`) to provide `glibc` support required by modern OrcaSlicer AppImages.

## 2.3.2.2
- Added native healthchecks to accurately reflect container startup state


All notable changes to the App will be documented in this file.

## [2.3.2.1] - 2026-06-10
- **Pre-compiled Images**: The add-on now pulls directly from the pre-built `ghcr.io/maziggy/orca-slicer-api` image instead of compiling from source. This eliminates build failures on platforms lacking Git/BuildKit and dramatically speeds up installation.

## [2.3.2] - 2026-06-09
- **Upstream Sync**: Adopted consistent versioning scheme matching the underlying OrcaSlicer version (`2.3.2`).

## [1.1] - 2026-05-15
- Initial stable release of the dedicated Slicer API sidecar container.
