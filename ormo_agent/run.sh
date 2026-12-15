#!/bin/sh
# Starts the Ormo agent with the app's options. Home Assistant writes them to
# /data/options.json; the agent keeps its token and device ID in /data too.
set -eu

OPTIONS=/data/options.json
option() { jq -r --arg key "$1" '.[$key] // ""' "$OPTIONS"; }

SERVER="$(option server)"
CODE="$(option install_code)"
NAME="$(option name)"

# Report "Home Assistant OS 17.0" rather than this app's Alpine. The agent reads the
# platform from an os-release file in HOST_ETC.
HOST_ETC=/tmp/host-etc
mkdir -p "$HOST_ETC"
supervisor() {
  [ -n "${SUPERVISOR_TOKEN:-}" ] || return 0
  wget -qO- --header "Authorization: Bearer ${SUPERVISOR_TOKEN}" "http://supervisor$1" 2>/dev/null \
    | jq -r "$2 // \"\"" 2>/dev/null || true
}
OS_VERSION="$(supervisor /os/info .data.version)"
printf 'ID="Home Assistant OS"\nVERSION_ID="%s"\n' "$OS_VERSION" > "$HOST_ETC/os-release"

# The app's own hostname is its container's (e.g. 1a2b3c4d-ormo-agent), so report the
# machine's, as set in Home Assistant under Settings → System → Network.
HOST_NAME="$(supervisor /host/info .data.hostname)"

if [ ! -s /data/token ] && [ -z "$CODE" ]; then
  echo "Add an install code in the app's Configuration tab: Ormo → Add machine → Home Assistant." >&2
  exit 1
fi

export HOST_ETC
if [ -n "$HOST_NAME" ]; then
  export ORMO_HOSTNAME="$HOST_NAME"
fi
export ORMO_ENDPOINT="${SERVER%/}/v1/ingest"
export ORMO_STATE_DIR=/data
# The data partition, where Home Assistant keeps everything, as this machine's disk.
export ORMO_DISKS=/data=/
# Apps only see their own processes, so a process list would just show the agent.
export ORMO_TOP_PROCS=0
# The code and name reach the agent through the environment, never a command line.
export ORMO_INSTALL_CODE="$CODE"
export ORMO_NAME="$NAME"

exec /usr/local/bin/ormo-agent
