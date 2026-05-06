#!/usr/bin/env bash
set -euo pipefail

# YOLO Detection System - Linux/macOS One-Click Startup Script
# Starts FastAPI backend + Vite frontend simultaneously
# Press Ctrl+C to stop both services

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

CONDA_ENV="yolov12"
BACKEND_PORT=8000
FRONTEND_PORT=3000

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Cleanup function: kill child processes on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}[INFO] Stopping services...${NC}"
    if [ -n "${BACKEND_PID:-}" ] && kill -0 "$BACKEND_PID" 2>/dev/null; then
        kill "$BACKEND_PID" 2>/dev/null || true
        wait "$BACKEND_PID" 2>/dev/null || true
        echo -e "${GREEN}[OK] Backend stopped${NC}"
    fi
    if [ -n "${FRONTEND_PID:-}" ] && kill -0 "$FRONTEND_PID" 2>/dev/null; then
        kill "$FRONTEND_PID" 2>/dev/null || true
        wait "$FRONTEND_PID" 2>/dev/null || true
        echo -e "${GREEN}[OK] Frontend stopped${NC}"
    fi
    exit 0
}

trap cleanup SIGINT SIGTERM EXIT

# Check conda
if ! command -v conda >/dev/null 2>&1; then
    echo -e "${RED}[ERROR] conda not found. Please install Miniconda/Anaconda first.${NC}"
    exit 1
fi

# Check conda environment
if ! conda env list | grep -q "^$CONDA_ENV "; then
    echo -e "${RED}[ERROR] Conda environment '$CONDA_ENV' not found.${NC}"
    echo "Run: conda create -n $CONDA_ENV python=3.11 -y && conda activate $CONDA_ENV && pip install -r requirements.txt"
    exit 1
fi

# Check if ports are in use
check_port() {
    local port=$1
    local name=$2
    if command -v lsof >/dev/null 2>&1; then
        if lsof -Pi :"$port" -sTCP:LISTEN -t >/dev/null 2>&1; then
            echo -e "${YELLOW}[WARN] Port $port is already in use. $name may conflict.${NC}"
        fi
    elif command -v ss >/dev/null 2>&1; then
        if ss -tln | grep -q ":$port "; then
            echo -e "${YELLOW}[WARN] Port $port is already in use. $name may conflict.${NC}"
        fi
    fi
}

check_port $BACKEND_PORT "Backend"
check_port $FRONTEND_PORT "Frontend"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  YOLO Detection System - Startup${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# === Start Backend ===
echo -e "${GREEN}[1/2] Starting FastAPI backend on port $BACKEND_PORT...${NC}"
conda run -n "$CONDA_ENV" --no-capture-output \
    python -m uvicorn app.main:app --host 0.0.0.0 --port "$BACKEND_PORT" &
BACKEND_PID=$!

# Wait for backend to be ready
for i in {1..30}; do
    if curl -s "http://localhost:$BACKEND_PORT/health" >/dev/null 2>&1; then
        echo -e "${GREEN}[OK] Backend ready at http://localhost:$BACKEND_PORT${NC}"
        break
    fi
    if ! kill -0 "$BACKEND_PID" 2>/dev/null; then
        echo -e "${RED}[ERROR] Backend failed to start.${NC}"
        exit 1
    fi
    sleep 0.5
done

# === Start Frontend ===
echo ""
echo -e "${GREEN}[2/2] Starting Vite frontend dev server on port $FRONTEND_PORT...${NC}"
cd "$SCRIPT_DIR/web"
npx vite --port "$FRONTEND_PORT" &
FRONTEND_PID=$!

# Wait for frontend to be ready
for i in {1..30}; do
    if curl -s "http://localhost:$FRONTEND_PORT" >/dev/null 2>&1; then
        echo -e "${GREEN}[OK] Frontend ready at http://localhost:$FRONTEND_PORT${NC}"
        break
    fi
    if ! kill -0 "$FRONTEND_PID" 2>/dev/null; then
        echo -e "${RED}[ERROR] Frontend failed to start.${NC}"
        exit 1
    fi
    sleep 0.5
done

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  All services running!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "  Frontend: ${GREEN}http://localhost:$FRONTEND_PORT${NC}"
echo -e "  Backend:  ${GREEN}http://localhost:$BACKEND_PORT${NC}"
echo -e "  API Docs: ${GREEN}http://localhost:$BACKEND_PORT/docs${NC}"
echo ""
echo -e "  Press ${YELLOW}Ctrl+C${NC} to stop all services."
echo ""

# Wait for either process to exit
wait "$BACKEND_PID" "$FRONTEND_PID"
