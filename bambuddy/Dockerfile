# https://contributors.home-assistant.io/apps/guides/dockerfile/
ARG BAMBUDDY_VERSION="1.4.1"
ARG BUILD_FROM="ghcr.io/home-assistant/base-debian:trixie"

FROM ghcr.io/maziggy/bambuddy:${BAMBUDDY_VERSION} AS builder
FROM $BUILD_FROM

LABEL \
  org.opencontainers.image.title="Home Assistant Add-on: Bambuddy add-on" \
  org.opencontainers.image.description="A powerful, self-hosted print archive and management system for Bambu Lab 3D printers." \
  org.opencontainers.image.source="https://github.com/connormxy/homeassistant-addon-bambuddy" \
  org.opencontainers.image.licenses="MIT License"

WORKDIR /app

# Install system dependencies (Debian Trixie package names, incl. t64 transition)
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
  python3 \
  python3-pip \
  python3-venv \
  build-essential \
  ca-certificates \
  curl \
  ffmpeg \
  iproute2 \
  openssh-client \
  patch \
  libstdc++6 \
  libjpeg62-turbo \
  libpng16-16t64 \
  libtiff6 \
  libwebp7 \
  && rm -rf /var/lib/apt/lists/*

# Install Python dependencies into an isolated venv (avoids Debian Trixie
# dist-packages uninstall-no-record-file errors on pip/packaging, and drops
# BuildKit-only cache mounts so HAOS Supervisor Docker builds cleanly).
# Upgrade pip >= 26.1.2 first to mitigate CVE-2026-6357.
ENV VIRTUAL_ENV=/opt/venv
ENV PATH="/opt/venv/bin:${PATH}"
COPY --from=builder /app/requirements.txt /app/requirements.lock ./
RUN python3 -m venv "${VIRTUAL_ENV}" \
  && "${VIRTUAL_ENV}/bin/python3" -m pip install --root-user-action=ignore --no-cache-dir --upgrade 'pip>=26.1.2' \
  && "${VIRTUAL_ENV}/bin/python3" -m pip install --root-user-action=ignore --no-cache-dir \
  --prefer-binary \
  -r requirements.lock

COPY --from=builder /app /app

# Apply add-on patches cleanly (zero fuzz) and byte-compile every patched module
COPY library_symlink_path.patch notification_service.patch obico_bounding_box.patch obico_monitoring_mqtt.patch /tmp/patches/
RUN patch --fuzz=0 -p1 -d /app < /tmp/patches/library_symlink_path.patch \
  && patch --fuzz=0 -p1 -d /app < /tmp/patches/notification_service.patch \
  && patch --fuzz=0 -p1 -d /app < /tmp/patches/obico_bounding_box.patch \
  && patch --fuzz=0 -p1 -d /app < /tmp/patches/obico_monitoring_mqtt.patch \
  && rm -rf /tmp/patches \
  && python3 -m py_compile \
    /app/backend/app/utils/safe_path.py \
    /app/backend/app/api/routes/library.py \
    /app/backend/app/api/routes/archives.py \
    /app/backend/app/services/archive.py \
    /app/backend/app/services/notification_service.py \
    /app/backend/app/services/obico_detection.py \
    /app/backend/app/services/mqtt_ha_discovery.py \
    /app/backend/app/services/mqtt_relay.py

ENV PYTHONUNBUFFERED=1
ENV DATA_DIR=/app/data
ENV LOG_DIR=/app/logs
ENV MALLOC_ARENA_MAX=2
ENV MPLCONFIGDIR=/tmp/matplotlib

# Copy root filesystem and normalize LF + executable bit (guards against Windows CRLF checkouts)
COPY rootfs /
RUN sed -i 's/\r$//' /etc/s6-overlay/s6-rc.d/bambuddy/type /etc/s6-overlay/s6-rc.d/bambuddy/run /etc/s6-overlay/s6-rc.d/bambuddy/finish /app/scripts/init_settings.py \
  && chmod +x /etc/s6-overlay/s6-rc.d/bambuddy/run /etc/s6-overlay/s6-rc.d/bambuddy/finish

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD curl -fsS http://127.0.0.1:8000/health || exit 1
