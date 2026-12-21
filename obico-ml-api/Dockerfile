ARG OBICO_ML_VERSION="2026.12.5"

FROM ghcr.io/thespaghettidetective/obico-ml-api-cpu:${OBICO_ML_VERSION}

ARG BUILD_DATE
ARG BUILD_REF
ARG BUILD_VERSION

LABEL \
    org.opencontainers.image.title="Bambuddy Obico ML API" \
    org.opencontainers.image.description="A headless Obico ML API sidecar container for local AI print-failure detection in Bambuddy." \
    org.opencontainers.image.vendor="Connorxy" \
    org.opencontainers.image.authors="Connorxy" \
    org.opencontainers.image.licenses="AGPL-3.0" \
    org.opencontainers.image.url="https://github.com/connormxy/homeassistant-addon-bambuddy" \
    org.opencontainers.image.source="https://github.com/connormxy/homeassistant-addon-bambuddy" \
    org.opencontainers.image.documentation="https://github.com/connormxy/homeassistant-addon-bambuddy/tree/main/obico-ml-api" \
    org.opencontainers.image.created="${BUILD_DATE}" \
    org.opencontainers.image.revision="${BUILD_REF}" \
    org.opencontainers.image.version="${BUILD_VERSION}"

ENV \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY addon_wsgi.py /app/addon_wsgi.py
COPY entrypoint.py /app/entrypoint.py

EXPOSE 3333

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -fsS http://127.0.0.1:3333/hc/ || exit 1

CMD ["python3", "/app/entrypoint.py"]
