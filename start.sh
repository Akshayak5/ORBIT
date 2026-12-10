#!/bin/bash
#chmod +x start.sh
#./start.sh

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"


export DB_HOST="${DB_HOST:-127.0.0.1}"
export DB_PORT="${DB_PORT:-3306}"
export DB_USER="${DB_USER:-ems}"
export DB_PASSWORD="${DB_PASSWORD:?Set DB_PASSWORD first}"
export DB_NAME="${DB_NAME:-ems}"

echo "Starting EMS backend..."
echo "  DB: $DB_USER@$DB_HOST:$DB_PORT/$DB_NAME"

cd "$PROJECT_DIR/backend" || exit 1

python3 api.py &
BACKEND_PID=$!

sleep 3

echo "Starting EMS frontend..."

cd "$PROJECT_DIR/frontend" || exit 1

python3 -m http.server 5500 &
FRONTEND_PID=$!

echo ""
echo "=============================="
echo " EMS WEBSITE STARTED"
echo "=============================="
echo "Frontend: http://localhost:5500"
echo "Backend:  http://localhost:5000"
echo "=============================="
echo "Press Ctrl+C to stop both."

trap 'kill $BACKEND_PID $FRONTEND_PID 2>/dev/null' EXIT

wait