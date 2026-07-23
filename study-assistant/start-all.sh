#!/usr/bin/env bash
# Starts the backend, AI service, and frontend in separate background
# processes with logs written to /tmp. Run from the repo root.
#
# Usage:  ./start-all.sh
# Stop:   ./stop-all.sh

set -e
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Starting backend on :8000..."
(cd "$ROOT/backend" && source venv/bin/activate && \
  nohup uvicorn app.main:app --reload --port 8000 > /tmp/backend.log 2>&1 &)

sleep 2

echo "Starting AI service on :8001..."
(cd "$ROOT/ai" && source venv/bin/activate && \
  nohup uvicorn app.main:app --reload --port 8001 > /tmp/ai.log 2>&1 &)

sleep 2

echo "Starting frontend on :5173..."
(cd "$ROOT/frontend" && nohup npm run dev > /tmp/frontend.log 2>&1 &)

echo ""
echo "All three services are starting in the background."
echo "  Frontend:    http://localhost:5173"
echo "  Backend:     http://localhost:8000/docs"
echo "  AI service:  http://localhost:8001/docs"
echo ""
echo "Logs: /tmp/{backend,ai,frontend}.log"
echo "Stop everything with: ./stop-all.sh"
