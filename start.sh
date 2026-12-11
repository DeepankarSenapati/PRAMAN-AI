#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
export GOOGLE_APPLICATION_CREDENTIALS="${GOOGLE_APPLICATION_CREDENTIALS:-/Users/deepankar/Desktop/SALES-MAI/salesmaiserviceaccountsall/service-account-uat.json}"

echo "================================================================"
echo "  MAHINDRA PRAMAN-AI | Sovereign Local ZBC & RFQ Execution OS"
echo "  Model: gemini-4-hydrogen (Local Service Account Auth)"
echo "  Backend:  http://127.0.0.1:8000"
echo "  Frontend: http://127.0.0.1:5173"
echo "================================================================"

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
