# run `chmod +x scripts/build_layer.sh` before running script
# then run `./scripts/build_layer.sh` to create the layer

#!/usr/bin/env bash
set -euo pipefail

# Resolve repo root regardless of where the script is invoked from
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LAYER_DIR="${REPO_ROOT}/layer_build"

rm -rf "${LAYER_DIR}/python" "${LAYER_DIR}/ingestion_deps.zip"
mkdir -p "${LAYER_DIR}/python"

pip install \
  --platform manylinux2014_x86_64 \
  --target="${LAYER_DIR}/python" \
  --implementation cp \
  --python-version 3.13 \
  --only-binary=:all: \
  "psycopg[binary]" python-dotenv

cd "${LAYER_DIR}"
zip -r ingestion_deps.zip python/ > /dev/null