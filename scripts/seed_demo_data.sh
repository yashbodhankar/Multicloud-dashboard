#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

export MONGODB_URI="${MONGODB_URI:-mongodb://localhost:27018}"
export MONGODB_DB="${MONGODB_DB:-cloudshield}"

cd "${REPO_ROOT}/backend"
python -m app.infrastructure.fixtures
