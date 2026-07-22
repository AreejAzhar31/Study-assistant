#!/usr/bin/env bash
# Stops the three services started by start-all.sh.
pkill -f "uvicorn app.main:app --reload --port 8000" 2>/dev/null && echo "Stopped backend" || echo "Backend not running"
pkill -f "uvicorn app.main:app --reload --port 8001" 2>/dev/null && echo "Stopped AI service" || echo "AI service not running"
pkill -f "vite" 2>/dev/null && echo "Stopped frontend" || echo "Frontend not running"
