#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
DEFAULT_SIM_PATH="$(cd "$ROOT_DIR/.." && pwd)/electoral_sim"
ELECTORAL_SIM_PATH="${ELECTORAL_SIM_PATH:-$DEFAULT_SIM_PATH}"

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Error: '$1' is required but not installed." >&2
    exit 1
  fi
}

require_cmd python3
require_cmd npm

if [ ! -d "$ELECTORAL_SIM_PATH" ]; then
  echo "Error: electoral_sim was not found at: $ELECTORAL_SIM_PATH" >&2
  echo "Set ELECTORAL_SIM_PATH to your local electoral_sim checkout and rerun." >&2
  exit 1
fi

echo "Using electoral_sim from: $ELECTORAL_SIM_PATH"

echo "==> Setting up backend virtual environment"
if [ ! -d "$BACKEND_DIR/.venv" ]; then
  python3 -m venv "$BACKEND_DIR/.venv"
fi

"$BACKEND_DIR/.venv/bin/pip" install --upgrade pip >/dev/null
"$BACKEND_DIR/.venv/bin/pip" install -e "$ELECTORAL_SIM_PATH" -e "$BACKEND_DIR"

if [ ! -f "$BACKEND_DIR/.env" ]; then
  cp "$BACKEND_DIR/.env.example" "$BACKEND_DIR/.env"
  echo "Created backend/.env from backend/.env.example"
fi

if [ -n "${OPENAI_API_KEY:-}" ]; then
  python3 - <<PY
from pathlib import Path
path = Path(r"$BACKEND_DIR/.env")
text = path.read_text()
lines = text.splitlines()
updated = False
for idx, line in enumerate(lines):
    if line.startswith("OPENAI_API_KEY="):
        lines[idx] = "OPENAI_API_KEY=${OPENAI_API_KEY}"
        updated = True
        break
if not updated:
    lines.append("OPENAI_API_KEY=${OPENAI_API_KEY}")
path.write_text("\n".join(lines) + "\n")
PY
  echo "Stored OPENAI_API_KEY in backend/.env"
fi

echo "==> Installing frontend dependencies"
cd "$FRONTEND_DIR"
npm install

echo
echo "Setup complete."
echo "Next steps:"
echo "  1. Make sure backend/.env contains your OPENAI_API_KEY"
echo "  2. Run ./scripts/dev.sh"
echo
echo "Optional:"
echo "  - Set ELECTORAL_SIM_PATH if your local electoral_sim checkout is not next to this repo"
echo "  - Export OPENAI_API_KEY before setup to prefill backend/.env"
