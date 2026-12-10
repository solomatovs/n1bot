#!/bin/bash
set -eu

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

unset PYTHONHOME PYTHONPATH
export PYTHONUNBUFFERED=1

export PATH="$PROJECT_DIR/.venv/bin:$PATH"

export BOBA_BASE="$PROJECT_DIR/compose"
export KRB5_CONFIG="$BOBA_BASE/conf/krb/krb5.conf"
export BOBA_APP_ROOT="$PROJECT_DIR/packages/agents/boba-chainlit/assets"
export BOBA_DATA="$BOBA_BASE/data/debug"
export BOBA_MODELS="$PROJECT_DIR/build/out/models"

export BOBA_INSTANCE_ID=dev
export BOBA_MESSAGING=local
export BOBA_TOOL_LAUNCHER=process

mkdir -p "$BOBA_DATA/workspace"

exec "$PROJECT_DIR/.venv/bin/python" -m boba.chainlit.main \
  --config "$BOBA_BASE/conf/config.toml" "$@"
