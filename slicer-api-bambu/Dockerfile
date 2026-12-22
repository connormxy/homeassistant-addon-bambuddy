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

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN sed -i 's/\r$//' /usr/local/bin/entrypoint.sh && chmod +x /usr/local/bin/entrypoint.sh

EXPOSE 3001

HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -fsS http://127.0.0.1:3001/health || exit 1

CMD ["/usr/local/bin/entrypoint.sh"]
