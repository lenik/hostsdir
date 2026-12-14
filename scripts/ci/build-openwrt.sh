#!/usr/bin/env bash
# Build the OpenWrt arch:all .ipk via packaging/openwrt (host Meson; no SDK).
# Usage: build-openwrt.sh [outdir]
set -euo pipefail

OUTDIR=${1:-"dist/openwrt-all"}

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
NAME=$(basename "$ROOT")

if [ ! -f "$ROOT/packaging/openwrt/Makefile" ]; then
  echo "build-openwrt: missing packaging/openwrt/Makefile" >&2
  exit 1
fi

mkdir -p "$OUTDIR"
OUTDIR=$(cd "$OUTDIR" && pwd)

# Ensure build deps (CI runners may be minimal).
need=()
command -v meson >/dev/null 2>&1 || need+=(meson)
command -v ninja >/dev/null 2>&1 || need+=(ninja-build)
command -v asciidoctor >/dev/null 2>&1 || need+=(asciidoctor)
command -v msgfmt >/dev/null 2>&1 || need+=(gettext)
command -v python3 >/dev/null 2>&1 || need+=(python3)
command -v dpkg-parsechangelog >/dev/null 2>&1 || need+=(dpkg-dev)
if [ "${#need[@]}" -gt 0 ]; then
  if command -v apt-get >/dev/null 2>&1; then
    sudo apt-get update -qq
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${need[@]}"
  else
    echo "build-openwrt: missing tools: ${need[*]}" >&2
    exit 1
  fi
fi

make -C "$ROOT/packaging/openwrt" clean local

shopt -s nullglob
ipks=("$ROOT"/packaging/openwrt/out/"${NAME}"_*.ipk)
if [ "${#ipks[@]}" -eq 0 ]; then
  echo "build-openwrt: no .ipk produced under packaging/openwrt/out/" >&2
  exit 1
fi

cp -a "${ipks[@]}" "$OUTDIR/"
(
  cd "$OUTDIR"
  zip -qr "${NAME}-openwrt-all.zip" ./*.ipk
)
echo "build-openwrt: wrote $OUTDIR"
ls -la "$OUTDIR"
