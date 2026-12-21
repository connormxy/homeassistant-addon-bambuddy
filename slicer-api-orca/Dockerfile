FROM node:22-bookworm AS build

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

# Pin and cache-bust upstream orca-slicer-api checkout right before cloning.
ARG ORCA_API_SHA=a6357139e4d952186fd00983264db28d378d4e12
RUN set -e; \
    git clone --branch bambuddy/profile-resolver https://github.com/maziggy/orca-slicer-api.git /app/api; \
    cd /app/api; \
    git checkout --detach "${ORCA_API_SHA}"; \
    chmod +x scripts/fetch-bundled-profiles.sh; \
    scripts/fetch-bundled-profiles.sh /app/squashfs-root "${ORCA_VERSION}" /app/bundled-profiles; \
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

EXPOSE 3003

HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -fsS http://127.0.0.1:3003/health || exit 1

CMD ["node", "-e", "const fs=require('fs'),http=require('http'),cp=require('child_process');(async()=>{let dp=process.env.DATA_PATH||'';if(!dp){let id='';if(process.env.SUPERVISOR_TOKEN){const raw=await new Promise((res,rej)=>{const req=http.get('http://supervisor/addons/self/info',{headers:{Authorization:'Bearer '+process.env.SUPERVISOR_TOKEN},timeout:5000},r=>{let b='';r.on('data',c=>b+=c);r.on('end',()=>r.statusCode===200?res(b):rej(new Error('HTTP '+r.statusCode)));});req.on('error',rej);req.on('timeout',()=>{req.destroy();rej(new Error('timeout'));});});const parsed=JSON.parse(raw);id=(parsed&&parsed.data&&parsed.data.slug)||'';if(!id)throw new Error('Empty slug from /addons/self/info');}else{id=process.env.HOSTNAME||'';}const low=id.toLowerCase();dp=low.includes('local')?'/share/bambuddy-local/slicer/orca':low.includes('dev')?'/share/bambuddy-dev/slicer/orca':'/share/bambuddy/slicer/orca';}fs.mkdirSync(dp,{recursive:true});console.log('Using DATA_PATH='+dp);let stopping=false;const child=cp.spawn(process.execPath,['/app/dist/index.js'],{stdio:'inherit',env:{...process.env,DATA_PATH:dp}});for(const sig of ['SIGTERM','SIGINT']){process.on(sig,()=>{stopping=true;child.kill(sig);});}child.on('exit',(code,sig)=>{if(stopping&&sig)process.exit(0);if(sig){process.removeAllListeners(sig);process.kill(process.pid,sig);}process.exit(code??1);});})().catch(e=>{console.error('FATAL resolving DATA_PATH:',e.message);process.exit(1);});"]
