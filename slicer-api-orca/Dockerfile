FROM node:26-bookworm AS build

ARG ORCA_VERSION=2.5.4
ARG TARGETARCH
ARG BUILD_ARCH

WORKDIR /app

# Download official OrcaSlicer AppImage (amd64 & aarch64) from OrcaSlicer/OrcaSlicer.
# set -e + curl -f + retries prevent silent extraction failures on transient GitHub 504s.
# chmod -R a+rX fixes 0700 directory permissions introduced in OrcaSlicer 2.5.0+.
RUN set -e; \
    ARCH="${TARGETARCH:-${BUILD_ARCH:-amd64}}"; \
    case "$ARCH" in \
        aarch64|arm64) \
            echo "Downloading official ARM64 AppImage from OrcaSlicer/OrcaSlicer v${ORCA_VERSION}..."; \
            URL="https://github.com/OrcaSlicer/OrcaSlicer/releases/download/v${ORCA_VERSION}/OrcaSlicer_Linux_AppImage_Ubuntu2404_aarch64_V${ORCA_VERSION}.AppImage"; \
            ;; \
        amd64|x86_64) \
            echo "Downloading official AMD64 AppImage from OrcaSlicer/OrcaSlicer v${ORCA_VERSION}..."; \
            URL="https://github.com/OrcaSlicer/OrcaSlicer/releases/download/v${ORCA_VERSION}/OrcaSlicer_Linux_AppImage_Ubuntu2404_V${ORCA_VERSION}.AppImage"; \
            ;; \
        *) \
            echo "ERROR: Unsupported architecture: $ARCH" >&2; \
            exit 1; \
            ;; \
    esac; \
    curl -fL --retry 10 --retry-all-errors --retry-delay 30 -o orca.AppImage "$URL"; \
    chmod +x orca.AppImage; \
    ./orca.AppImage --appimage-extract > /dev/null; \
    rm orca.AppImage; \
    chmod -R a+rX squashfs-root; \
    if [ -n "$(find squashfs-root -type d ! -perm -o=rx)" ]; then \
        echo "ERROR: squashfs-root has directories other users cannot enter" >&2; \
        exit 1; \
    fi; \
    if [ ! -f squashfs-root/resources/profiles/BBL.json ] && [ ! -f squashfs-root/resources/profiles/BBL.opc ]; then \
        echo "ERROR: extracted AppImage has no resources/profiles/BBL.json or BBL.opc" >&2; \
        exit 1; \
    fi

# Pin and cache-bust upstream orca-slicer-api checkout by immutable SHA (no mutable branch dependency).
ARG ORCA_API_SHA=a6357139e4d952186fd00983264db28d378d4e12
RUN set -e; \
    mkdir -p /app/api; \
    cd /app/api; \
    git init; \
    git remote add origin https://github.com/maziggy/orca-slicer-api.git; \
    for attempt in 1 2 3; do \
        git fetch --depth 1 origin "${ORCA_API_SHA}" && break; \
        [ "$attempt" -eq 3 ] && exit 1; \
        sleep 10; \
    done; \
    git checkout FETCH_HEAD; \
    chmod +x scripts/fetch-bundled-profiles.sh; \
    for attempt in 1 2 3; do \
        scripts/fetch-bundled-profiles.sh /app/squashfs-root "${ORCA_VERSION}" /app/bundled-profiles && break; \
        [ "$attempt" -eq 3 ] && exit 1; \
        sleep 10; \
    done; \
    npm ci; \
    npm run build; \
    npm prune --omit=dev

FROM ubuntu:24.04

LABEL \
  org.opencontainers.image.title="Bambuddy Slicer API (OrcaSlicer)" \
  org.opencontainers.image.description="A headless OrcaSlicer sidecar container for cloud-independent slicing in Bambuddy." \
  org.opencontainers.image.source="https://github.com/connormxy/homeassistant-addon-bambuddy" \
  org.opencontainers.image.licenses="AGPL-3.0-or-later"

# Install runtime dependencies and Node.js 22 (dropping bundled npm/corepack from runtime)
RUN apt-get update \
    && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
       curl ca-certificates gnupg \
    && mkdir -p /etc/apt/keyrings \
    && curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg \
    && echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_22.x nodistro main" | tee /etc/apt/sources.list.d/nodesource.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
       nodejs \
       libgl1 libgl1-mesa-dri libegl1 libopengl0 libglu1-mesa \
       libsm6 libice6 libmspack0 \
       libgtk-3-0 \
       libgstreamer1.0-0 libgstreamer-plugins-base1.0-0 \
       libwebkit2gtk-4.1-0 \
    && update-ca-certificates \
    && rm -rf /usr/lib/node_modules/npm /usr/lib/node_modules/corepack \
          /usr/bin/npm /usr/bin/npx /usr/bin/corepack \
    && rm -rf /var/lib/apt/lists/*

COPY --from=build /app/api/dist/src /app/dist
COPY --from=build /app/api/node_modules /app/node_modules
COPY --from=build /app/squashfs-root /app/squashfs-root
COPY --from=build /app/bundled-profiles /app/bundled-profiles

ENV PORT=3003 \
    ORCASLICER_PATH=/app/squashfs-root/AppRun \
    BUNDLED_PROFILES_PATH=/app/bundled-profiles/BBL \
    DATA_PATH="" \
    NODE_ENV=production \
    SLICER_FLAVOR=orca

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN sed -i 's/\r$//' /usr/local/bin/entrypoint.sh && chmod +x /usr/local/bin/entrypoint.sh

EXPOSE 3003

HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -fsS http://127.0.0.1:3003/health || exit 1

CMD ["/usr/local/bin/entrypoint.sh"]
