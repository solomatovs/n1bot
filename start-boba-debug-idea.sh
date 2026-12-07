#!/bin/bash
set -eu

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

unset PYTHONHOME PYTHONPATH
export PYTHONUNBUFFERED=1

export PATH="$PROJECT_DIR/.venv/bin:$PROJECT_DIR/runtime/third/bin:$PATH"
export LD_LIBRARY_PATH="$PROJECT_DIR/runtime/third/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

export KRB5_CONFIG="$PROJECT_DIR/compose/chainlit/conf/krb/krb5.conf"
export BOBA_BASE="$PROJECT_DIR/debug/chainlit"
export BOBA_APP_ROOT="$PROJECT_DIR/packages/agents/boba-chainlit/assets"
export BOBA_DATA="$PROJECT_DIR/debug/chainlit/data"
export BOBA_MODELS="$PROJECT_DIR/runtime/models"

export BOBA_PORT=8611
export BOBA_URL_PREFIX=/alexeyk500/boba-debug
export BOBA_INSTANCE_ID=dev
export BOBA_MESSAGING=local
export BOBA_TOOL_LAUNCHER=process

mkdir -p "$BOBA_DATA/workspace"

exec "$PROJECT_DIR/.venv/bin/python" -m boba.chainlit.main \
  --config "$PROJECT_DIR/debug/chainlit/conf/config.toml" "$@"
