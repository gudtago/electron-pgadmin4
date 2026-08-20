#!/usr/bin/env bash
set -euo pipefail
# build-pgadmin.sh
# Builds a self-contained pgAdmin4 runtime using PyInstaller.
#
# Target: Debian 13 (trixie) runtime. This script builds inside the current machine or a compatible Docker container.
# Adjust PGADMIN_VERSION if you have a different target.
#
# Usage:
#  cd python
#  ./build-pgadmin.sh
#
# Artifacts:
#  python/dist/pgadmin4-desktop  (single-file binary if --onefile used)
#
PGADMIN_VERSION=${PGADMIN_VERSION:-"9.14"}
VENV_DIR="${VENV_DIR:-.venv}"
DIST_DIR="dist"
BUILD_DIR="build"
OUTPUT_NAME="${OUTPUT_NAME:-pgadmin4-desktop}"

echo "Building pgAdmin4 runtime (version ${PGADMIN_VERSION}) in venv ${VENV_DIR} ..."

python3 -m venv "${VENV_DIR}"
# shellcheck disable=SC1091
source "${VENV_DIR}/bin/activate"

python -m pip install --upgrade pip setuptools wheel
# Pin pyinstaller to a reasonably recent stable release; adjust if needed
pip install "pyinstaller>=5.0,<6.0"
# Attempt to install pgAdmin4 from pip. If you use a different distribution (apt), adjust accordingly.
pip install "pgadmin4==${PGADMIN_VERSION}" || {
  echo "pip install pgadmin4==${PGADMIN_VERSION} failed; try installing manually or use the appropriate package name."
  exit 1
}

# Use helper to print --add-data and --add-binary args
echo "Detecting package data for pgAdmin..."
ADDITIONS=$(python3 generate-pyinstaller-spec.py || true)
if [ -z "$ADDITIONS" ]; then
  echo "Warning: generate-pyinstaller-spec.py produced no additional arguments; you may need to add --add-data manually."
fi

# Construct pyinstaller command
PYINSTALLER_ARGS=(--noconfirm --clean --onefile --name "$OUTPUT_NAME" start_pgadmin.py)

# Append dynamic args
# The generator prints lines like: --add-data "src:dest"
if [ -n "$ADDITIONS" ]; then
  while IFS= read -r line; do
    # Skip comment/warning lines
    if [[ "$line" =~ ^\# ]]; then
      echo "$line"
      continue
    fi
    # Append parsed argument (eval to allow quoted strings)
    eval "PYINSTALLER_ARGS+=( $line )"
  done <<<"$ADDITIONS"
fi

echo "Running PyInstaller with args: ${PYINSTALLER_ARGS[*]}"
pyinstaller "${PYINSTALLER_ARGS[@]}"

# On success, copy output to a deterministic folder easier for electron packaging
mkdir -p "${DIST_DIR}/pgadmin"
# If --onefile, pyinstaller puts binary in dist/<OUTPUT_NAME>
if [ -f "dist/${OUTPUT_NAME}" ]; then
  cp "dist/${OUTPUT_NAME}" "${DIST_DIR}/pgadmin/${OUTPUT_NAME}"
  chmod +x "${DIST_DIR}/pgadmin/${OUTPUT_NAME}"
else
  # fallback: copy whole dist folder if not onefile
  cp -r dist/* "${DIST_DIR}/pgadmin/"
fi

echo "pgAdmin build complete. Artifacts in ${DIST_DIR}/pgadmin"
deactivate
