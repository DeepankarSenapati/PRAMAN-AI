#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
export GOOGLE_APPLICATION_CREDENTIALS="${GOOGLE_APPLICATION_CREDENTIALS:-/Users/deepankar/Desktop/SALES-MAI/salesmaiserviceaccountsall/service-account-uat.json}"

echo "========================================================================"
echo "  PRAMAN-AI v2.0 | Sovereign Multi-Vertical Cost Intelligence & B2B API"
echo "  Active Plugins:  PRAMAN-BUILD | SOLAR | CLAIM | FREIGHT | AUTO"
echo "  AI Model:        gemini-4-hydrogen (100% Local Service Account Auth)"
echo "  Frontend UI:     http://127.0.0.1:5173"
echo "  Backend & API:   http://127.0.0.1:8000  (B2B API: /api/v1/audit)"
echo "========================================================================"

cleanup() {
  echo ""
  echo "Shutting down local PRAMAN-AI servers..."
  kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
}
trap cleanup EXIT INT TERM

(cd "$ROOT_DIR/backend" && .venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000) &
BACKEND_PID=$!

(cd "$ROOT_DIR/frontend" && npm run dev -- --host 127.0.0.1 --port 5173) &
FRONTEND_PID=$!

wait
