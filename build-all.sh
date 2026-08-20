#!/usr/bin/env bash
set -euo pipefail
# build-all.sh - orchestrate building the pgAdmin binary and packaging the Electron .deb
#
# Run this on Debian 13 (or inside docker/Dockerfile.debian13). It:
#  - builds pgAdmin binary with PyInstaller,
#  - copies artifacts into electron/extraResources,
#  - runs npm install and electron-builder to create a .deb
#
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "${ROOT_DIR}"

echo "1) Build pgAdmin binary"
pushd python
./build-pgadmin.sh
popd

echo "2) Copy artifacts into electron/ extraResources (overwrites)"
rm -rf electron/pgadmin || true
mkdir -p electron/pgadmin
cp -r python/dist/pgadmin/* electron/pgadmin/
chmod +x electron/pgadmin/* || true

echo "3) Build electron package"
pushd electron
# install deps
npm install
# build (creates .deb in electron/dist/)
npm run build
popd

echo "Done. Installer artifacts will be in electron/dist/."
