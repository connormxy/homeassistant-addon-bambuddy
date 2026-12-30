#!/bin/sh
set -eu

FLAVOR="${SLICER_FLAVOR:-bambu}"

if [ -z "${DATA_PATH:-}" ]; then
  if [ -n "${SUPERVISOR_TOKEN:-}" ]; then
    SUP_SOCK="${SUPERVISOR_SOCKET:-/run/supervisor/api/supervisor.sock}"
    if [ -S "$SUP_SOCK" ]; then
      RAW="$(curl -fsS --max-time 5 --unix-socket "$SUP_SOCK" -H "Authorization: Bearer ${SUPERVISOR_TOKEN}" http://localhost/addons/self/info)" || {
        echo "FATAL resolving DATA_PATH: failed to query Supervisor Unix socket ($SUP_SOCK) /addons/self/info" >&2
        exit 1
      }
    else
      RAW="$(curl -fsS --max-time 5 -H "Authorization: Bearer ${SUPERVISOR_TOKEN}" http://supervisor/addons/self/info)" || {
        echo "FATAL resolving DATA_PATH: failed to query http://supervisor/addons/self/info" >&2
        exit 1
      }
    fi
    ID="$(printf '%s' "$RAW" | node -e "const d=JSON.parse(require('fs').readFileSync(0,'utf8')); const s=(d&&d.data&&d.data.slug)||''; if(!s) process.exit(1); process.stdout.write(s);")" || {
      echo "FATAL resolving DATA_PATH: empty or invalid slug from /addons/self/info" >&2
      exit 1
    }
  else
    ID="${HOSTNAME:-}"
  fi

  LOW="$(printf '%s' "$ID" | tr '[:upper:]' '[:lower:]')"
  case "$LOW" in
    *local*) DATA_PATH="/share/bambuddy-local/slicer/${FLAVOR}" ;;
    *dev*)   DATA_PATH="/share/bambuddy-dev/slicer/${FLAVOR}" ;;
    *)       DATA_PATH="/share/bambuddy/slicer/${FLAVOR}" ;;
  esac
fi

mkdir -p "$DATA_PATH"
export DATA_PATH
echo "Using DATA_PATH=${DATA_PATH}"
exec node -e "for(const s of ['SIGTERM','SIGINT'])process.on(s,()=>process.exit(0));import('/app/dist/index.js').catch(e=>{console.error(e);process.exit(1);});"
