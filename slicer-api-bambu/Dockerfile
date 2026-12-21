ARG BAMBUDDY_RELEASE="bambuddy-1.4.0"

FROM ghcr.io/maziggy/bambu-studio-api:${BAMBUDDY_RELEASE}

LABEL \
  org.opencontainers.image.title="Bambuddy Slicer API (Bambu Studio)" \
  org.opencontainers.image.description="A headless Bambu Studio sidecar container for cloud-independent slicing in Bambuddy." \
  org.opencontainers.image.source="https://github.com/connormxy/homeassistant-addon-bambuddy" \
  org.opencontainers.image.licenses="AGPL-3.0-or-later"

ENV PORT=3001 \
    DATA_PATH="" \
    SLICER_FLAVOR=bambu

EXPOSE 3001

HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -fsS http://127.0.0.1:3001/health || exit 1

CMD ["sh", "-c", "set -e; if [ -z \"${DATA_PATH:-}\" ]; then ID=\"\"; if [ -n \"${SUPERVISOR_TOKEN:-}\" ]; then ID=$(curl -fsS --max-time 3 -H \"Authorization: Bearer ${SUPERVISOR_TOKEN}\" http://supervisor/addons/self/info 2>/dev/null | grep -o '\"slug\"[[:space:]]*:[[:space:]]*\"[^\"]*\"' | head -n 1 | cut -d'\"' -f4 || true); fi; [ -n \"$ID\" ] || ID=\"${HOSTNAME:-}\"; case \"$(printf '%s' \"$ID\" | tr '[:upper:]' '[:lower:]')\" in *local*) DATA_PATH=/share/bambuddy-local/slicer/bambu ;; *dev*) DATA_PATH=/share/bambuddy-dev/slicer/bambu ;; *) DATA_PATH=/share/bambuddy/slicer/bambu ;; esac; fi; export DATA_PATH; mkdir -p \"$DATA_PATH\"; echo \"Using DATA_PATH=${DATA_PATH}\"; exec node /app/dist/index.js"]
